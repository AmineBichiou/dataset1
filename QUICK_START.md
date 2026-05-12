# 🚀 RAILWAY DEPLOYMENT — QUICK START

## TL;DR (2 minutes)

### 1. Create GitHub Repo
```bash
cd c:\Users\Amine\Desktop\dataset1
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/real-estate-api.git
git branch -M main
git push -u origin main
```

### 2. Deploy to Railway
Go to: https://railway.app/new
- Click "GitHub Repo"
- Select your repository
- Watch logs
- Copy URL when green ✅

### 3. Test Your API
```bash
curl https://YOUR_RAILWAY_URL/health
```

---

## 📡 API Usage

### Get Recommendations
```bash
curl -X POST https://YOUR_RAILWAY_URL/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "budget_tnd": 500000,
    "surface_min": 100,
    "governorate": "Nabeul",
    "top_n": 5
  }'
```

### Python Example
```python
import requests

url = "https://YOUR_RAILWAY_URL/recommend"
data = {
    "budget_tnd": 500000,
    "surface_min": 100,
    "governorate": "Nabeul",
    "top_n": 5
}

response = requests.post(url, json=data)
print(response.json())
```

---

## ⚡ Alternative: CLI Deploy (2 minutes)

```bash
npm install -g @railway/cli
railway login
cd c:\Users\Amine\Desktop\dataset1
railway init
railway up
```

---

## 📊 What You Get

✅ Live API at: `https://xxx.railway.app`  
✅ Auto-trained models  
✅ Free HTTPS  
✅ Real-time logs  
✅ Easy scaling  

---

## 🔗 Links You'll Need

- Railway: https://railway.app
- GitHub: https://github.com
- Docs: See README.md in your folder

---

## 📞 If Something Goes Wrong

1. Check Railway logs (red errors = problems)
2. Run locally first: `python app.py`
3. Verify `models/` folder exists
4. Check `requirements.txt` has all packages

---

Done! Your API should be live in **~10 minutes** 🎉
