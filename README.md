# 🍱 Local Food Wastage Management System

A full-stack data project built with **Python**, **SQLite**, **SQL**, and **Streamlit** that connects surplus food providers with NGOs and individuals in need.

---

## 📁 Project Structure

```
food_wastage_project/
│
├── app.py                  ← Main Streamlit application
├── queries.py              ← All 15 SQL analysis queries
├── generate_data.py        ← Generates 4 CSV datasets
├── db_setup.py             ← Creates SQLite DB and loads CSVs
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
│
└── data/
    ├── providers_data.csv
    ├── receivers_data.csv
    ├── food_listings_data.csv
    └── claims_data.csv
```

---

## ⚙️ Setup Instructions

### Step 1 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Generate Dataset
```bash
python generate_data.py
```

### Step 3 — Create Database
```bash
python db_setup.py
```

### Step 4 — Run the App
```bash
streamlit run app.py
```
App opens at → **http://localhost:8501**

---

## 🗂️ Dataset Description

| File | Records | Description |
|------|---------|-------------|
| `providers_data.csv` | 100 | Restaurants, hotels, grocery stores donating food |
| `receivers_data.csv` | 80 | NGOs, community centers, individuals claiming food |
| `food_listings_data.csv` | 300 | All available food items listed for donation |
| `claims_data.csv` | 400 | Food claims made by receivers |

---

## 📊 15 SQL Queries Covered

| # | Question |
|---|----------|
| Q1 | Providers & receivers per city |
| Q2 | Provider type contributing most food |
| Q3 | Contact info of all providers |
| Q4 | Top 10 receivers by claims |
| Q5 | Total food quantity available |
| Q6 | City with highest listings |
| Q7 | Most common food types |
| Q8 | Claims per food item |
| Q9 | Providers with most completed claims |
| Q10 | Claim status % (Completed/Pending/Cancelled) |
| Q11 | Average quantity per receiver |
| Q12 | Most claimed meal type |
| Q13 | Total donation per provider |
| Q14 | Food expiring in next 7 days |
| Q15 | Unclaimed food listings |

---

## 🖥️ App Pages

| Page | Features |
|------|----------|
| 🏠 Home Dashboard | KPI metrics, 4 charts, recent claims |
| 📋 Food Listings | Filter by city, food type, meal type, provider type |
| 📊 SQL Query Explorer | Run any of 15 queries, auto-chart, CSV download |
| ✏️ CRUD Operations | Add/Update/Delete listings, Add claims |
| 📈 EDA & Analytics | City analysis, food trends, expiry alerts |
| 📞 Provider Directory | Searchable contact directory |

---

## 🛠️ Tech Stack

- **Python 3.10+**
- **SQLite** (portable, no MySQL install needed)
- **Pandas** — data manipulation
- **Streamlit** — web UI
- **Plotly** — interactive charts

---

## 👨‍💻 Author
Deepak G — AI & Data Science, CMR Institute of Technology, Bengaluru (2024)
