"""
generate_data.py
Run this FIRST to create all 4 CSV datasets.
Usage: python generate_data.py
"""

import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
CITIES = ["Bengaluru", "Mumbai", "Chennai", "Delhi", "Hyderabad", "Pune", "Kolkata", "Ahmedabad"]
PROVIDER_TYPES = ["Restaurant", "Grocery Store", "Supermarket", "Hotel", "Bakery", "Catering Service"]
RECEIVER_TYPES = ["NGO", "Community Center", "Individual", "Orphanage", "Old Age Home", "School"]
FOOD_TYPES = ["Vegetarian", "Non-Vegetarian", "Vegan"]
MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snacks"]
CLAIM_STATUSES = ["Completed", "Pending", "Cancelled"]

FOOD_ITEMS = [
    "Rice", "Dal", "Chapati", "Biryani", "Sambar", "Idli", "Dosa", "Poha",
    "Bread", "Vegetables", "Fruits Mix", "Pasta", "Soup", "Salad", "Paneer Curry",
    "Chicken Curry", "Fish Fry", "Egg Bhurji", "Upma", "Khichdi", "Pongal",
    "Paratha", "Curd Rice", "Lemon Rice", "Pulao", "Sandwiches", "Cake Slices",
    "Cookies", "Fruit Juice", "Milk"
]

PROVIDER_NAMES = [
    "Annapoorna Restaurant", "Fresh Mart", "Star Supermarket", "Taj Hotels",
    "Golden Bakery", "Spice Garden", "City Catering", "Namma Kadai",
    "Paradise Restaurant", "Reliance Fresh", "More Supermarket", "ITC Hotel",
    "Sweetness Bakery", "Royal Catering", "Green Valley Restaurant",
    "BigBazaar", "Saravana Bhavan", "Haldirams", "MTR Foods", "Udupi Palace"
]

RECEIVER_NAMES = [
    "Seva Trust NGO", "Asha Community Center", "Ravi Kumar", "Smile Orphanage",
    "Sunset Old Age Home", "Govt. School No.5", "Helping Hands NGO",
    "Unity Community Hall", "Priya Sharma", "Rainbow Children Home",
    "Elders Care Home", "St. Mary School", "Care Foundation", "New Hope NGO",
    "Arogya Community Center", "Mohan Das", "Sunrise Orphanage",
    "Green Park Community", "Lakshmi NGO", "City School No.3"
]

# ─────────────────────────────────────────────
# 1. PROVIDERS (100 records)
# ─────────────────────────────────────────────
providers = []
for i in range(1, 101):
    providers.append({
        "Provider_ID": i,
        "Name": random.choice(PROVIDER_NAMES) + f" #{i}",
        "Type": random.choice(PROVIDER_TYPES),
        "Address": f"{random.randint(1,200)}, {random.choice(['MG Road','Brigade Road','Residency Road','Park Street','Anna Salai'])}",
        "City": random.choice(CITIES),
        "Contact": f"+91 {random.randint(7000000000, 9999999999)}"
    })

providers_df = pd.DataFrame(providers)
providers_df.to_csv("data/providers_data.csv", index=False)
print(f"✅ providers_data.csv created — {len(providers_df)} records")

# ─────────────────────────────────────────────
# 2. RECEIVERS (80 records)
# ─────────────────────────────────────────────
receivers = []
for i in range(1, 81):
    receivers.append({
        "Receiver_ID": i,
        "Name": random.choice(RECEIVER_NAMES) + f" #{i}",
        "Type": random.choice(RECEIVER_TYPES),
        "City": random.choice(CITIES),
        "Contact": f"+91 {random.randint(7000000000, 9999999999)}"
    })

receivers_df = pd.DataFrame(receivers)
receivers_df.to_csv("data/receivers_data.csv", index=False)
print(f"✅ receivers_data.csv created — {len(receivers_df)} records")

# ─────────────────────────────────────────────
# 3. FOOD LISTINGS (300 records)
# ─────────────────────────────────────────────
food_listings = []
base_date = datetime.now()

for i in range(1, 301):
    provider = random.choice(providers)
    days_offset = random.randint(-5, 30)  # some already expired, some future
    expiry = (base_date + timedelta(days=days_offset)).strftime("%Y-%m-%d")

    food_listings.append({
        "Food_ID": i,
        "Food_Name": random.choice(FOOD_ITEMS),
        "Quantity": random.randint(5, 200),
        "Expiry_Date": expiry,
        "Provider_ID": provider["Provider_ID"],
        "Provider_Type": provider["Type"],
        "Location": provider["City"],
        "Food_Type": random.choice(FOOD_TYPES),
        "Meal_Type": random.choice(MEAL_TYPES)
    })

food_df = pd.DataFrame(food_listings)
food_df.to_csv("data/food_listings_data.csv", index=False)
print(f"✅ food_listings_data.csv created — {len(food_df)} records")

# ─────────────────────────────────────────────
# 4. CLAIMS (400 records)
# ─────────────────────────────────────────────
claims = []
food_ids = [f["Food_ID"] for f in food_listings]
receiver_ids = [r["Receiver_ID"] for r in receivers]

for i in range(1, 401):
    days_back = random.randint(0, 90)
    ts = (base_date - timedelta(days=days_back, hours=random.randint(0,23),
                                minutes=random.randint(0,59)))
    claims.append({
        "Claim_ID": i,
        "Food_ID": random.choice(food_ids),
        "Receiver_ID": random.choice(receiver_ids),
        "Status": random.choices(CLAIM_STATUSES, weights=[60, 30, 10])[0],
        "Timestamp": ts.strftime("%Y-%m-%d %H:%M:%S")
    })

claims_df = pd.DataFrame(claims)
claims_df.to_csv("data/claims_data.csv", index=False)
print(f"✅ claims_data.csv created — {len(claims_df)} records")

print("\n🎉 All 4 datasets generated in /data folder!")
