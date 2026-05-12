"""
Flask API for Real Estate Recommendation System
Deployed to Railway
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import pickle
import os
from sklearn.neighbors import NearestNeighbors

app = Flask(__name__)
CORS(app)

# ============================================================================
# Load Pre-trained Models
# ============================================================================
models_dir = 'models'
if not os.path.exists(models_dir):
    raise RuntimeError("Models directory not found. Run 'python train_model.py' first.")

with open(os.path.join(models_dir, 'rf_model.pkl'), 'rb') as f:
    rf_clf = pickle.load(f)

with open(os.path.join(models_dir, 'scaler.pkl'), 'rb') as f:
    scaler = pickle.load(f)

with open(os.path.join(models_dir, 'feature_cols.pkl'), 'rb') as f:
    feature_cols = pickle.load(f)

with open(os.path.join(models_dir, 'label_encoders.pkl'), 'rb') as f:
    label_encoders = pickle.load(f)

with open(os.path.join(models_dir, 'data_model.pkl'), 'rb') as f:
    data_model = pickle.load(f)

# Precompute scaled features for all properties
X_scaled = scaler.transform(data_model[feature_cols].values)
pca2 = None  # Load if needed for visualizations

print("✅ Models loaded successfully")

# ============================================================================
# Helper Functions
# ============================================================================
def build_client_profile(budget_tnd, surface_min, gouvernorat, 
                        pool=0, furnished=0, beach_view=0):
    """Build and normalize client preference vector"""
    pref = data_model[feature_cols].median().values.copy()
    pref[feature_cols.index('Area')] = surface_min
    pref[feature_cols.index('pool')] = pool
    pref[feature_cols.index('furnished')] = furnished
    pref[feature_cols.index('beach_view')] = beach_view
    return scaler.transform(pref.reshape(1, -1))

def filter_candidates(budget_tnd, gouvernorat, surface_min):
    """Filter properties by client criteria"""
    mask = (
        (data_model['price_tnd'] <= budget_tnd) &
        (data_model['governorate'].str.lower() == gouvernorat.lower()) &
        (data_model['Area'] >= surface_min) &
        (data_model['attractif'] == 1)
    )
    candidates = data_model[mask].copy()
    
    # Fallback if no results
    if len(candidates) == 0:
        mask = (
            (data_model['price_tnd'] <= budget_tnd) & 
            (data_model['Area'] >= surface_min) & 
            (data_model['attractif'] == 1)
        )
        candidates = data_model[mask].copy()
    
    return candidates

# ============================================================================
# API Endpoints
# ============================================================================

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model': 'KNN + Random Forest Recommendation System',
        'properties_count': len(data_model)
    })

@app.route('/recommend', methods=['POST'])
def recommend():
    """
    POST endpoint for real estate recommendations
    
    Request body:
    {
        "budget_tnd": 500000,
        "surface_min": 100,
        "governorate": "Nabeul",
        "pool": 1,
        "furnished": 1,
        "beach_view": 0,
        "top_n": 5,
        "knn_neighbors": 25
    }
    """
    try:
        payload = request.get_json()
        
        # Extract parameters
        budget_tnd = payload.get('budget_tnd', 500000)
        surface_min = payload.get('surface_min', 100)
        governorate = payload.get('governorate', 'Nabeul')
        pool = payload.get('pool', 0)
        furnished = payload.get('furnished', 0)
        beach_view = payload.get('beach_view', 0)
        top_n = payload.get('top_n', 5)
        knn_neighbors = payload.get('knn_neighbors', 25)
        
        # Validate inputs
        if budget_tnd <= 0 or surface_min <= 0:
            return jsonify({'error': 'Invalid budget or surface'}), 400
        
        # ── STEP 1: KNN — Generate Candidates ──────────────────────────
        client_vec = build_client_profile(budget_tnd, surface_min, governorate, 
                                         pool, furnished, beach_view)
        candidates = filter_candidates(budget_tnd, governorate, surface_min)
        
        if len(candidates) == 0:
            return jsonify({
                'error': 'No properties match criteria',
                'budget': budget_tnd,
                'surface_min': surface_min,
                'governorate': governorate
            }), 404
        
        n_neighbors = min(knn_neighbors, len(candidates))
        X_candidates = X_scaled[candidates.index]
        
        knn = NearestNeighbors(
            n_neighbors=n_neighbors,
            metric='euclidean',
            algorithm='ball_tree',
            n_jobs=-1
        )
        knn.fit(X_candidates)
        
        distances, indices = knn.kneighbors(client_vec)
        distances = distances[0]
        indices = indices[0]
        
        # Build KNN pool
        knn_pool = []
        for rank, (dist, idx) in enumerate(zip(distances, indices), 1):
            row = candidates.iloc[idx]
            knn_score = 1 / (1 + dist)
            knn_pool.append({
                'original_idx': candidates.index[idx],
                'knn_rank': rank,
                'knn_score': round(knn_score, 4),
                'price_tnd': int(row['price_tnd']),
                'Area': float(row['Area']),
                'pieces': int(row['pieces']),
                'room': int(row['room']),
                'bathroom': int(row['bathroom']),
                'amenity_score': int(row['amenity_score']),
                'location': str(row['location']),
                'city': str(row['city']),
                'governorate': str(row['governorate']),
                'attractivite_score': round(row['attractivite_score'], 4)
            })
        
        knn_pool_df = pd.DataFrame(knn_pool)
        
        # ── STEP 2: Random Forest — Final Ranking ──────────────────────
        pool_X = X_scaled[knn_pool_df['original_idx'].values]
        rf_probas = rf_clf.predict_proba(pool_X)[:, 1]
        
        knn_pool_df['rf_proba'] = rf_probas.round(4)
        knn_pool_df['score_final'] = (
            0.30 * knn_pool_df['knn_score'] +
            0.70 * knn_pool_df['rf_proba']
        ).round(4)
        
        # Get top N recommendations
        final_recs = knn_pool_df.sort_values('score_final', ascending=False).head(top_n)
        
        # Format response
        recommendations = []
        for idx, row in final_recs.iterrows():
            recommendations.append({
                'rank': len(recommendations) + 1,
                'score': row['score_final'],
                'rf_probability': row['rf_proba'],
                'knn_score': row['knn_score'],
                'details': {
                    'price_tnd': row['price_tnd'],
                    'surface_m2': row['Area'],
                    'pieces': row['pieces'],
                    'rooms': row['room'],
                    'bathrooms': row['bathroom'],
                    'amenities': row['amenity_score'],
                    'location': row['location'],
                    'city': row['city'],
                    'governorate': row['governorate'],
                    'attractiveness': row['attractivite_score']
                }
            })
        
        return jsonify({
            'success': True,
            'client_profile': {
                'budget_tnd': budget_tnd,
                'surface_min': surface_min,
                'governorate': governorate,
                'pool': bool(pool),
                'furnished': bool(furnished),
                'beach_view': bool(beach_view)
            },
            'pipeline': {
                'knn_candidates_generated': len(knn_pool_df),
                'final_recommendations': len(recommendations)
            },
            'recommendations': recommendations
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/stats', methods=['GET'])
def stats():
    """Get dataset statistics"""
    return jsonify({
        'total_properties': len(data_model),
        'features': len(feature_cols),
        'price_range': {
            'min': int(data_model['price_tnd'].min()),
            'max': int(data_model['price_tnd'].max()),
            'mean': int(data_model['price_tnd'].mean())
        },
        'surface_range': {
            'min': float(data_model['Area'].min()),
            'max': float(data_model['Area'].max()),
            'mean': float(data_model['Area'].mean())
        },
        'governorates': data_model['governorate'].nunique(),
        'attractive_properties': int(data_model['attractif'].sum())
    })

@app.route('/', methods=['GET'])
def index():
    """API documentation"""
    return jsonify({
        'name': 'Real Estate Recommendation API',
        'version': '1.0.0',
        'endpoints': {
            'GET /health': 'Health check',
            'GET /stats': 'Dataset statistics',
            'POST /recommend': 'Get property recommendations',
            'GET /': 'This message'
        },
        'example_request': {
            'budget_tnd': 500000,
            'surface_min': 100,
            'governorate': 'Nabeul',
            'pool': 1,
            'furnished': 1,
            'beach_view': 0,
            'top_n': 5,
            'knn_neighbors': 25
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
