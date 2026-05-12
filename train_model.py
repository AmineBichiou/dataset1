"""
Train and save the KNN + Random Forest recommendation model.
This script should be run once to generate the trained models.
"""

import pandas as pd
import numpy as np
import pickle
import os
from sklearn.preprocessing import StandardScaler, LabelEncoder, MinMaxScaler
from sklearn.neighbors import NearestNeighbors
from sklearn.ensemble import RandomForestClassifier
from sklearn.decomposition import PCA

# ============================================================================
# 1. Load and Clean Data
# ============================================================================
print("Loading data...")
data = pd.read_csv('data.csv')

# Remove duplicates
data.drop_duplicates(inplace=True)

# Remove records without price
data.dropna(subset=['price_tnd'], inplace=True)

# Drop unnecessary columns
data.drop(columns=['id', 'price_eur'], inplace=True)

# Remove outliers
data = data[data['Area'].isna() | (data['Area'] <= 2000)]
data = data[data['distance_to_capital'].isna() | (data['distance_to_capital'] <= 200)]

Q1 = data['price_tnd'].quantile(0.25)
Q3 = data['price_tnd'].quantile(0.75)
IQR = Q3 - Q1
data = data[(data['price_tnd'] >= Q1 - 1.5*IQR) & (data['price_tnd'] <= Q3 + 1.5*IQR)]

# ============================================================================
# 2. Create Attractiveness Score
# ============================================================================
print("Computing attractiveness score...")
mms = MinMaxScaler()

data['prix_m2'] = data['price_tnd'] / data['Area']
prix_m2_filled = data['prix_m2'].fillna(data['prix_m2'].median())
data['score_prix_m2'] = 1 - mms.fit_transform(prix_m2_filled.values.reshape(-1, 1))

amenity_cols = ['garage', 'garden', 'concierge', 'beach_view', 'mountain_view',
                'pool', 'elevator', 'furnished', 'equipped_kitchen',
                'central_heating', 'air_conditioning']
data['amenity_score'] = data[amenity_cols].sum(axis=1)
data['score_amenity'] = mms.fit_transform(data[['amenity_score']])

dist_filled = data['distance_to_capital'].fillna(data['distance_to_capital'].median())
data['score_distance'] = 1 - mms.fit_transform(dist_filled.values.reshape(-1, 1))

data['attractivite_score'] = (
    0.40 * data['score_prix_m2'] +
    0.35 * data['score_amenity'] +
    0.25 * data['score_distance']
)

median_att = data['attractivite_score'].median()
data['attractif'] = (data['attractivite_score'] >= median_att).astype(int)

# ============================================================================
# 3. Feature Preparation
# ============================================================================
print("Preparing features...")
for col in ['governorate', 'city', 'location', 'age', 'state']:
    data[col] = data[col].astype(str).str.strip()

label_encoders = {}
for col in ['governorate', 'city', 'location', 'age', 'state']:
    le_col = LabelEncoder()
    data[col + '_enc'] = le_col.fit_transform(data[col].astype(str))
    label_encoders[col] = le_col

for col in ['pieces', 'room', 'bathroom', 'Area', 'latt', 'long']:
    data[col] = data[col].fillna(data[col].median())

feature_cols = [
    'Area', 'pieces', 'room', 'bathroom',
    'distance_to_capital', 'latt', 'long',
    'garage', 'garden', 'concierge', 'beach_view', 'mountain_view',
    'pool', 'elevator', 'furnished', 'equipped_kitchen',
    'central_heating', 'air_conditioning',
    'governorate_enc', 'city_enc', 'location_enc', 'age_enc', 'state_enc'
]

data_model = data.dropna(subset=feature_cols).copy()
data_model.reset_index(drop=True, inplace=True)

X = data_model[feature_cols].values
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ============================================================================
# 4. Train Random Forest
# ============================================================================
print("Training Random Forest model...")
rf_clf = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    min_samples_leaf=5,
    class_weight='balanced',
    random_state=42,
    n_jobs=-1
)
rf_clf.fit(X_scaled, data_model['attractif'])

# ============================================================================
# 5. Save Models
# ============================================================================
print("Saving models...")
models_dir = 'models'
os.makedirs(models_dir, exist_ok=True)

with open(os.path.join(models_dir, 'rf_model.pkl'), 'wb') as f:
    pickle.dump(rf_clf, f)

with open(os.path.join(models_dir, 'scaler.pkl'), 'wb') as f:
    pickle.dump(scaler, f)

with open(os.path.join(models_dir, 'feature_cols.pkl'), 'wb') as f:
    pickle.dump(feature_cols, f)

with open(os.path.join(models_dir, 'label_encoders.pkl'), 'wb') as f:
    pickle.dump(label_encoders, f)

with open(os.path.join(models_dir, 'data_model.pkl'), 'wb') as f:
    pickle.dump(data_model, f)

print(f"✅ Models saved to {models_dir}/")
print(f"   - RF model trained on {len(data_model)} properties")
print(f"   - Features: {len(feature_cols)} dimensions")
