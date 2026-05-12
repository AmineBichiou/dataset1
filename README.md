# Real Estate Recommendation System — Railway Deployment

This is a production-ready API for real estate recommendations using **KNN + Random Forest**.

## 🚀 Quick Deploy to Railway

### Option 1: Direct Railway Deploy (Recommended)

1. **Create a Railway account** at https://railway.app (sign up with GitHub)

2. **Connect your repository** (if using GitHub):
   - Fork this repository or push to your GitHub repo
   - Go to https://railway.app/dashboard
   - Click "New Project" → "GitHub Repo"
   - Select your repository

3. **Or deploy from CLI**:
   ```bash
   npm install -g @railway/cli
   railway login
   railway init
   railway deploy
   ```

4. **Configure environment (if needed)**:
   ```bash
   PORT=5000  # Railway automatically assigns PORT
   ```

### Option 2: Manual Railway Setup

1. Create a new project at https://railway.app/dashboard
2. Add your project files:
   - Copy your project to a new directory
   - Initialize git: `git init`
   - Add Railway remote: `railway init` (follow CLI prompts)

3. Push your code:
   ```bash
   git add .
   git commit -m "Initial commit"
   railway up
   ```

---

## 📋 Prerequisites

- Python 3.8+
- data.csv in the project directory
- All dependencies in requirements.txt

---

## 🔧 Local Setup & Testing

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Train the Model

```bash
python train_model.py
```

This generates:
- `models/rf_model.pkl` — trained Random Forest
- `models/scaler.pkl` — feature scaler
- `models/feature_cols.pkl` — feature names
- `models/label_encoders.pkl` — categorical encoders
- `models/data_model.pkl` — the dataset

### 3. Run Locally

```bash
python app.py
```

Server starts at `http://localhost:5000`

---

## 📡 API Endpoints

### ✅ Health Check
```bash
GET /health
```
**Response:**
```json
{
  "status": "healthy",
  "model": "KNN + Random Forest Recommendation System",
  "properties_count": 4521
}
```

### 📊 Dataset Statistics
```bash
GET /stats
```
**Response:**
```json
{
  "total_properties": 4521,
  "features": 25,
  "price_range": {"min": 25000, "max": 1500000, "mean": 350000},
  "surface_range": {"min": 20, "max": 2000, "mean": 150},
  "governorates": 24,
  "attractive_properties": 2260
}
```

### 🏠 Get Recommendations
```bash
POST /recommend
Content-Type: application/json
```

**Request Body:**
```json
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
```

**Response:**
```json
{
  "success": true,
  "client_profile": {
    "budget_tnd": 500000,
    "surface_min": 100,
    "governorate": "Nabeul",
    "pool": true,
    "furnished": true,
    "beach_view": false
  },
  "pipeline": {
    "knn_candidates_generated": 25,
    "final_recommendations": 5
  },
  "recommendations": [
    {
      "rank": 1,
      "score": 0.8234,
      "rf_probability": 0.85,
      "knn_score": 0.78,
      "details": {
        "price_tnd": 480000,
        "surface_m2": 150,
        "pieces": 4,
        "rooms": 3,
        "bathrooms": 2,
        "amenities": 8,
        "location": "Hammamet",
        "city": "Hammamet",
        "governorate": "Nabeul",
        "attractiveness": 0.65
      }
    },
    ...
  ]
}
```

### 📄 API Documentation
```bash
GET /
```
Shows API info and example request

---

## 🧪 Test with cURL

### Health Check
```bash
curl https://your-railway-url.railway.app/health
```

### Get Recommendations
```bash
curl -X POST https://your-railway-url.railway.app/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "budget_tnd": 500000,
    "surface_min": 100,
    "governorate": "Nabeul",
    "pool": 1,
    "furnished": 1,
    "beach_view": 0,
    "top_n": 5,
    "knn_neighbors": 25
  }'
```

### Test Locally
```bash
curl -X POST http://localhost:5000/recommend \
  -H "Content-Type: application/json" \
  -d '{...}'
```

---

## 🐍 Python Test Script

```python
import requests
import json

BASE_URL = "http://localhost:5000"  # or your Railway URL

# Get recommendations
response = requests.post(f"{BASE_URL}/recommend", json={
    "budget_tnd": 500000,
    "surface_min": 100,
    "governorate": "Nabeul",
    "pool": 1,
    "furnished": 1,
    "beach_view": 0,
    "top_n": 5,
    "knn_neighbors": 25
})

print(json.dumps(response.json(), indent=2))
```

---

## 📦 Pipeline Architecture

```
CLIENT REQUEST
    ↓
┌─────────────────────────────────────────────┐
│  STEP 1: KNN — Generate Candidates          │
│  • Input: Client profile (budget, surface)  │
│  • Output: 25 similar properties            │
│  • Algorithm: k-nearest neighbors           │
└─────────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────────┐
│  STEP 2: Random Forest — Score & Rank       │
│  • Input: 25 KNN candidates                 │
│  • Output: P(attractive) for each property  │
│  • Final Score: 30% KNN + 70% RF            │
└─────────────────────────────────────────────┘
    ↓
TOP 5 RECOMMENDATIONS
```

---

## 🔑 Railway Configuration

### Auto Environment Variables
Railway automatically provides:
- `PORT` — exposed port for your service
- `DATABASE_URL` — if you add PostgreSQL

### Manual Env Variables
Add in Railway dashboard → Variables:
```
PORT=5000
FLASK_ENV=production
```

---

## 📊 Model Performance

| Metric | Value |
|--------|-------|
| Random Forest Accuracy (CV-5) | ~0.78 |
| Properties in Dataset | 4,521 |
| KNN Candidates Generated | 25 |
| Final Recommendations | 5 |
| Pipeline Time | ~50-100ms |

---

## 🐛 Troubleshooting

### Models not found
```
RuntimeError: Models directory not found
```
**Solution:** The Railway `release` command must run `python train_model.py` before the web service starts. Check Railway logs.

### Port issues
Railway assigns PORT automatically. The app reads it from environment:
```python
port = int(os.environ.get('PORT', 5000))
```

### Memory issues
If Railway deployment fails due to memory:
- Reduce number of Random Forest estimators in `train_model.py`
- Change `n_estimators=200` to `n_estimators=100`

### Slow response times
- Reduce `knn_neighbors` in request (from 25 to 10)
- Pre-compute KNN indices if dataset grows large

---

## 📁 Project Structure

```
.
├── app.py                    # Flask API (main entry point)
├── train_model.py           # Model training script
├── data.csv                 # Real estate dataset
├── requirements.txt         # Python dependencies
├── Procfile                 # Railway process config
├── models/                  # Generated after training
│   ├── rf_model.pkl         # Trained Random Forest
│   ├── scaler.pkl           # StandardScaler for features
│   ├── feature_cols.pkl     # Feature column names
│   ├── label_encoders.pkl   # Categorical label encoders
│   └── data_model.pkl       # Processed dataset
└── README.md                # This file
```

---

## 🚀 Next Steps

1. ✅ Train model locally: `python train_model.py`
2. ✅ Test API locally: `python app.py`
3. ✅ Deploy to Railway (see Quick Deploy section)
4. ✅ Test live API at: `https://your-railway-url.railway.app/health`
5. ✅ Use Python/cURL to make recommendations

---

## 📝 License

Your Project — 2024

---

## 💬 Support

Need help?
- Check Railway docs: https://docs.railway.app
- Flask docs: https://flask.palletsprojects.com
- Railway support: support@railway.app
