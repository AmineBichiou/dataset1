"""
Test script for the Real Estate Recommendation API
Usage:
  python test_api.py
  python test_api.py https://your-railway-url.railway.app
"""

import requests
import json
import sys

# Default to localhost, or use argument
base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5000"

print(f"\n{'='*70}")
print(f"Testing Real Estate Recommendation API")
print(f"Base URL: {base_url}")
print(f"{'='*70}\n")

# Test 1: Health Check
print("1️⃣  Testing Health Check...")
try:
    response = requests.get(f"{base_url}/health", timeout=5)
    if response.status_code == 200:
        print("✅ Health Check: PASSED")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"❌ Health Check: FAILED ({response.status_code})")
except Exception as e:
    print(f"❌ Health Check: ERROR - {e}")

print("\n" + "-"*70 + "\n")

# Test 2: Get Stats
print("2️⃣  Testing Statistics Endpoint...")
try:
    response = requests.get(f"{base_url}/stats", timeout=5)
    if response.status_code == 200:
        print("✅ Statistics: PASSED")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"❌ Statistics: FAILED ({response.status_code})")
except Exception as e:
    print(f"❌ Statistics: ERROR - {e}")

print("\n" + "-"*70 + "\n")

# Test 3: Get Recommendations
print("3️⃣  Testing Recommendation Endpoint...")

payload = {
    "budget_tnd": 500000,
    "surface_min": 100,
    "governorate": "Nabeul",
    "pool": 1,
    "furnished": 1,
    "beach_view": 0,
    "top_n": 5,
    "knn_neighbors": 25
}

print(f"Request Payload:")
print(json.dumps(payload, indent=2))
print()

try:
    response = requests.post(
        f"{base_url}/recommend",
        json=payload,
        timeout=10
    )
    
    if response.status_code == 200:
        print("✅ Recommendation: PASSED")
        data = response.json()
        print(json.dumps(data, indent=2))
        
        # Print formatted recommendations
        if 'recommendations' in data and data['recommendations']:
            print("\n📊 Formatted Recommendations:")
            for rec in data['recommendations']:
                print(f"\n  Rank #{rec['rank']}")
                print(f"    Score: {rec['score']:.4f}")
                print(f"    Price: {rec['details']['price_tnd']:,} TND")
                print(f"    Surface: {rec['details']['surface_m2']:.0f} m²")
                print(f"    Location: {rec['details']['location']}, {rec['details']['city']}, {rec['details']['governorate']}")
                print(f"    Amenities: {rec['details']['amenities']}")
    else:
        print(f"❌ Recommendation: FAILED ({response.status_code})")
        print(f"Response: {response.text}")
except Exception as e:
    print(f"❌ Recommendation: ERROR - {e}")

print("\n" + "-"*70 + "\n")

# Test 4: API Documentation
print("4️⃣  Testing API Documentation...")
try:
    response = requests.get(f"{base_url}/", timeout=5)
    if response.status_code == 200:
        print("✅ Documentation: PASSED")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"❌ Documentation: FAILED ({response.status_code})")
except Exception as e:
    print(f"❌ Documentation: ERROR - {e}")

print("\n" + f"{'='*70}")
print("Testing Complete!")
print(f"{'='*70}\n")
