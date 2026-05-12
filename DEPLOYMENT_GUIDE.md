# 🚀 Railway Deployment Guide

## Step-by-Step Deployment Instructions

### Phase 1: Local Setup & Testing (5-10 minutes)

#### 1.1 Install Dependencies
```bash
pip install -r requirements.txt
```

#### 1.2 Train the Model
```bash
python train_model.py
```

**Expected output:**
```
Loading data...
Computing attractiveness score...
Preparing features...
Training Random Forest model...
Saving models...
✅ Models saved to models/
   - RF model trained on XXXX properties
   - Features: 25 dimensions
```

This creates:
- `models/rf_model.pkl` (trained Random Forest classifier)
- `models/scaler.pkl` (StandardScaler for feature normalization)
- `models/feature_cols.pkl` (list of feature column names)
- `models/label_encoders.pkl` (encoders for categorical variables)
- `models/data_model.pkl` (processed dataset)

#### 1.3 Run Locally
```bash
python app.py
```

**Expected output:**
```
✅ Models loaded successfully
 * Running on http://0.0.0.0:5000
 * Press CTRL+C to quit
```

#### 1.4 Test the API
In another terminal:
```bash
python test_api.py
```

Or with curl:
```bash
curl http://localhost:5000/health
```

---

### Phase 2: Deploy to Railway

#### 2.1 Create Railway Account
1. Go to https://railway.app
2. Sign up with GitHub (recommended for easy CI/CD)
3. Verify your email

#### 2.2 Deploy via GitHub (Easiest)

**Option A: Using GitHub Repository**

1. Push your project to GitHub:
```bash
git init
git add .
git commit -m "Initial commit: Real estate recommendation API"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

2. Go to https://railway.app/dashboard
3. Click "New Project"
4. Select "GitHub Repo"
5. Choose your repository
6. Follow the prompts
7. Railway automatically deploys (watch the logs!)

**Option B: Using Railway CLI**

1. Install Railway CLI:
```bash
npm install -g @railway/cli
```

2. Login:
```bash
railway login
```

3. Initialize project:
```bash
railway init
```

4. Deploy:
```bash
railway up
```

#### 2.3 What Railway Does Automatically

When you push:
1. **Detects Python project** (requirements.txt)
2. **Installs dependencies** (pip install -r requirements.txt)
3. **Runs release command** (python train_model.py) ← Models trained!
4. **Starts web service** (gunicorn app:app)
5. **Exposes public URL** ← Your API is live! 🎉

#### 2.4 Monitor Deployment

In Railway dashboard:
- Click your project
- Watch "Deployments" tab
- See logs in real-time
- Once green checkmark appears → API is ready!

---

### Phase 3: Use Your Live API

#### 3.1 Get Your URL

In Railway dashboard:
- Click your service
- Copy the "Public URL" (looks like: `https://xx-xx-xx.railway.app`)

#### 3.2 Test Health Endpoint
```bash
curl https://YOUR_PUBLIC_URL/health
```

#### 3.3 Get Recommendations
```bash
curl -X POST https://YOUR_PUBLIC_URL/recommend \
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

#### 3.4 Python Test Script
```bash
python test_api.py https://YOUR_PUBLIC_URL
```

---

## 🔧 Troubleshooting

### Problem: "ModuleNotFoundError" in Railway Logs

**Cause:** Missing dependency in requirements.txt

**Solution:**
```bash
# Locally, verify all imports work
python -c "import flask, pandas, sklearn"

# Update requirements
pip freeze > requirements.txt

# Push to Railway
git add requirements.txt
git commit -m "Fix: Update requirements.txt"
git push
```

---

### Problem: "Models directory not found"

**Cause:** `train_model.py` didn't run or failed

**Solution:**
1. Check Railway logs for error messages
2. Verify data.csv exists in repository
3. Re-run locally: `python train_model.py`
4. Push models/ folder if you want to pre-train (add to git, remove from .gitignore)

**OR:**
Wait for Railway to finish release command (check logs)

---

### Problem: API Returns "404 Not Found"

**Cause:** Server not responding

**Solution:**
1. Verify your URL is correct (check Railway dashboard)
2. Test health endpoint: `/health`
3. Check Railway logs for crashes

---

### Problem: Slow Response Times (>5 seconds)

**Cause:** Large dataset or many KNN neighbors

**Solution:**
- Reduce `knn_neighbors` in request (25 → 10)
- Optimize Random Forest: change `n_estimators=200` to `n_estimators=100` in `train_model.py`

---

## 📊 Monitoring Your API

### Check Logs
```bash
railway logs
```

### Monitor CPU/Memory
In Railway dashboard → Monitoring tab

### View API Requests
Each request is logged in Railway logs

---

## 🔐 Production Tips

### Add Rate Limiting
In `app.py`, add:
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/recommend', methods=['POST'])
@limiter.limit("10 per minute")
def recommend():
    ...
```

### Add Authentication (Optional)
```python
from flask_httpauth import HTTPBasicAuth

auth = HTTPBasicAuth()

@auth.verify_password
def verify_password(username, password):
    return username == "your_key" and password == "your_secret"

@app.route('/recommend', methods=['POST'])
@auth.login_required
def recommend():
    ...
```

### Set Up HTTPS
Railway automatically provides HTTPS (free SSL certificate)

---

## 📈 Scaling

### Increase Replicas
In Railway dashboard → Service settings:
- "Replicas": set to 2 or more (load balancing)

### Upgrade Machine
In Railway dashboard → Service settings:
- "Plan": choose higher tier for more CPU/RAM

---

## 🎯 Next Steps

1. ✅ Test locally with `python test_api.py`
2. ✅ Deploy to Railway (GitHub or CLI)
3. ✅ Monitor in Railway dashboard
4. ✅ Integrate with your frontend/app
5. ✅ Share your API URL!

---

## 📞 Support

- **Railway Docs**: https://docs.railway.app
- **Railway Status**: https://status.railway.app
- **Community**: https://discord.gg/railway

---

## 🎉 You're Done!

Your real estate recommendation API is now live and scalable! 🚀

Share your URL: `https://YOUR_PUBLIC_URL`

Example request:
```bash
curl -X POST https://YOUR_PUBLIC_URL/recommend \
  -H "Content-Type: application/json" \
  -d '{"budget_tnd": 500000, "surface_min": 100, "governorate": "Nabeul", "top_n": 5}'
```
