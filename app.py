"""
app.py  —  Local Food Wastage Management System
Run: streamlit run app.py
"""

import sqlite3
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import random
import os
from queries import QUERIES

# ─────────────────────────────────────────────
# AUTO CREATE DATABASE (works on Streamlit Cloud)
# ─────────────────────────────────────────────
def create_database():
    random.seed(42)

    CITIES = ["Bengaluru", "Mumbai", "Chennai", "Delhi", "Hyderabad", "Pune", "Kolkata", "Ahmedabad"]
    PROVIDER_TYPES = ["Restaurant", "Grocery Store", "Supermarket", "Hotel", "Bakery", "Catering Service"]
    RECEIVER_TYPES = ["NGO", "Community Center", "Individual", "Orphanage", "Old Age Home", "School"]
    FOOD_TYPES = ["Vegetarian", "Non-Vegetarian", "Vegan"]
    MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snacks"]
    CLAIM_STATUSES = ["Completed", "Pending", "Cancelled"]
    FOOD_ITEMS = ["Rice", "Dal", "Chapati", "Biryani", "Sambar", "Idli", "Dosa", "Poha",
                  "Bread", "Vegetables", "Fruits Mix", "Pasta", "Soup", "Salad", "Paneer Curry",
                  "Chicken Curry", "Fish Fry", "Egg Bhurji", "Upma", "Khichdi", "Pongal",
                  "Paratha", "Curd Rice", "Lemon Rice", "Pulao", "Sandwiches", "Cake Slices",
                  "Cookies", "Fruit Juice", "Milk"]
    PROVIDER_NAMES = ["Annapoorna Restaurant", "Fresh Mart", "Star Supermarket", "Taj Hotels",
                      "Golden Bakery", "Spice Garden", "City Catering", "Namma Kadai",
                      "Paradise Restaurant", "Reliance Fresh", "More Supermarket", "ITC Hotel",
                      "Sweetness Bakery", "Royal Catering", "Green Valley Restaurant",
                      "BigBazaar", "Saravana Bhavan", "Haldirams", "MTR Foods", "Udupi Palace"]
    RECEIVER_NAMES = ["Seva Trust NGO", "Asha Community Center", "Ravi Kumar", "Smile Orphanage",
                      "Sunset Old Age Home", "Govt. School No.5", "Helping Hands NGO",
                      "Unity Community Hall", "Priya Sharma", "Rainbow Children Home",
                      "Elders Care Home", "St. Mary School", "Care Foundation", "New Hope NGO",
                      "Arogya Community Center", "Mohan Das", "Sunrise Orphanage",
                      "Green Park Community", "Lakshmi NGO", "City School No.3"]

    conn = sqlite3.connect("food_wastage.db")
    cur  = conn.cursor()

    cur.executescript("""
        DROP TABLE IF EXISTS claims;
        DROP TABLE IF EXISTS food_listings;
        DROP TABLE IF EXISTS providers;
        DROP TABLE IF EXISTS receivers;

        CREATE TABLE providers (
            Provider_ID INTEGER PRIMARY KEY, Name TEXT, Type TEXT,
            Address TEXT, City TEXT, Contact TEXT
        );
        CREATE TABLE receivers (
            Receiver_ID INTEGER PRIMARY KEY, Name TEXT, Type TEXT,
            City TEXT, Contact TEXT
        );
        CREATE TABLE food_listings (
            Food_ID INTEGER PRIMARY KEY, Food_Name TEXT, Quantity INTEGER,
            Expiry_Date TEXT, Provider_ID INTEGER, Provider_Type TEXT,
            Location TEXT, Food_Type TEXT, Meal_Type TEXT
        );
        CREATE TABLE claims (
            Claim_ID INTEGER PRIMARY KEY, Food_ID INTEGER,
            Receiver_ID INTEGER, Status TEXT, Timestamp TEXT
        );
    """)

    # Insert providers
    providers = []
    for i in range(1, 101):
        providers.append((i, random.choice(PROVIDER_NAMES) + f" #{i}",
                          random.choice(PROVIDER_TYPES),
                          f"{random.randint(1,200)}, MG Road",
                          random.choice(CITIES),
                          f"+91 {random.randint(7000000000, 9999999999)}"))
    cur.executemany("INSERT INTO providers VALUES (?,?,?,?,?,?)", providers)

    # Insert receivers
    receivers = []
    for i in range(1, 81):
        receivers.append((i, random.choice(RECEIVER_NAMES) + f" #{i}",
                          random.choice(RECEIVER_TYPES),
                          random.choice(CITIES),
                          f"+91 {random.randint(7000000000, 9999999999)}"))
    cur.executemany("INSERT INTO receivers VALUES (?,?,?,?,?)", receivers)

    # Insert food listings
    base_date = datetime.now()
    food_listings = []
    for i in range(1, 301):
        p = random.choice(providers)
        expiry = (base_date + timedelta(days=random.randint(-5, 30))).strftime("%Y-%m-%d")
        food_listings.append((i, random.choice(FOOD_ITEMS), random.randint(5, 200),
                               expiry, p[0], p[2], p[4],
                               random.choice(FOOD_TYPES), random.choice(MEAL_TYPES)))
    cur.executemany("INSERT INTO food_listings VALUES (?,?,?,?,?,?,?,?,?)", food_listings)

    # Insert claims
    food_ids    = [f[0] for f in food_listings]
    receiver_ids = [r[0] for r in receivers]
    claims = []
    for i in range(1, 401):
        ts = (base_date - timedelta(days=random.randint(0, 90),
              hours=random.randint(0, 23), minutes=random.randint(0, 59)))
        claims.append((i, random.choice(food_ids), random.choice(receiver_ids),
                        random.choices(CLAIM_STATUSES, weights=[60, 30, 10])[0],
                        ts.strftime("%Y-%m-%d %H:%M:%S")))
    cur.executemany("INSERT INTO claims VALUES (?,?,?,?,?)", claims)

    conn.commit()
    conn.close()

# Run only if DB doesn't exist
if not os.path.exists("food_wastage.db"):
    create_database()

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Food Wastage Management System",
    page_icon="🍱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #F7F9F3; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1B4332 0%, #2D6A4F 60%, #40916C 100%);
    }
    [data-testid="stSidebar"] * { color: #D8F3DC !important; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: white;
        border: 1px solid #B7E4C7;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 2px 8px rgba(27,67,50,0.08);
    }
    [data-testid="metric-container"] label { color: #2D6A4F !important; font-weight: 600; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #1B4332 !important; font-size: 2rem !important; font-weight: 800;
    }

    /* Headers */
    h1 { color: #1B4332 !important; font-weight: 800; }
    h2, h3 { color: #2D6A4F !important; font-weight: 700; }

    /* Section cards */
    .section-card {
        background: white;
        border-radius: 14px;
        padding: 24px;
        margin: 12px 0;
        border-left: 5px solid #40916C;
        box-shadow: 0 2px 12px rgba(27,67,50,0.07);
    }

    /* Success / warning banners */
    .stSuccess { background: #D8F3DC !important; border-color: #40916C !important; }
    .stWarning { background: #FFF3CD !important; }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #2D6A4F, #40916C);
        color: white !important;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #1B4332, #2D6A4F);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(27,67,50,0.3);
    }

    /* Dataframe */
    .stDataFrame { border-radius: 10px; overflow: hidden; }

    /* Query description */
    .query-desc {
        background: #ECFDF5;
        border-radius: 8px;
        padding: 10px 16px;
        color: #065F46;
        font-size: 0.92rem;
        margin-bottom: 12px;
        border-left: 4px solid #34D399;
    }

    /* Page title bar */
    .page-header {
        background: linear-gradient(135deg, #1B4332, #40916C);
        color: white;
        padding: 20px 28px;
        border-radius: 14px;
        margin-bottom: 24px;
    }
    .page-header h2 { color: white !important; margin: 0; }
    .page-header p  { color: #B7E4C7; margin: 4px 0 0; }

    /* Expiry urgency */
    .urgent { color: #DC2626; font-weight: 700; }
    .soon   { color: #D97706; font-weight: 600; }
    .safe   { color: #16A34A; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATABASE CONNECTION
# ─────────────────────────────────────────────
@st.cache_resource
def get_connection():
    return sqlite3.connect("food_wastage.db", check_same_thread=False)

def run_query(sql, params=None):
    conn = get_connection()
    try:
        if params:
            return pd.read_sql_query(sql, conn, params=params)
        return pd.read_sql_query(sql, conn)
    except Exception as e:
        st.error(f"Query error: {e}")
        return pd.DataFrame()

def execute_write(sql, params=None):
    conn = get_connection()
    try:
        cur = conn.cursor()
        if params:
            cur.execute(sql, params)
        else:
            cur.execute(sql)
        conn.commit()
        return True
    except Exception as e:
        st.error(f"Write error: {e}")
        return False

# ─────────────────────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────────────────────
st.sidebar.markdown("## 🍱 Food Wastage\nManagement System")
st.sidebar.markdown("---")

PAGES = {
    "🏠 Home Dashboard":        "home",
    "📋 Food Listings":         "listings",
    "📊 SQL Query Explorer":    "queries",
    "✏️ CRUD Operations":       "crud",
    "📈 EDA & Analytics":       "eda",
    "📞 Provider Directory":    "directory",
}

page = st.sidebar.radio("Navigate", list(PAGES.keys()), label_visibility="collapsed")
current = PAGES[page]

st.sidebar.markdown("---")
st.sidebar.markdown("**Database Stats**")

total_providers  = run_query("SELECT COUNT(*) AS n FROM providers")
total_food       = run_query("SELECT COUNT(*) AS n FROM food_listings")
total_claims     = run_query("SELECT COUNT(*) AS n FROM claims")
completed_claims = run_query("SELECT COUNT(*) AS n FROM claims WHERE Status='Completed'")

if not total_providers.empty:
    st.sidebar.metric("Providers",       total_providers["n"].iloc[0])
    st.sidebar.metric("Food Listings",   total_food["n"].iloc[0])
    st.sidebar.metric("Total Claims",    total_claims["n"].iloc[0])
    st.sidebar.metric("Completed",       completed_claims["n"].iloc[0])

# ═══════════════════════════════════════════════
# PAGE 1: HOME DASHBOARD
# ═══════════════════════════════════════════════
if current == "home":
    st.markdown("""
    <div class="page-header">
        <h2>🍱 Local Food Wastage Management System</h2>
        <p>Connecting surplus food providers with those who need it most.</p>
    </div>
    """, unsafe_allow_html=True)

    # KPI row
    col1, col2, col3, col4, col5 = st.columns(5)

    total_qty     = run_query("SELECT SUM(Quantity) AS n FROM food_listings")
    total_recv    = run_query("SELECT COUNT(*) AS n FROM receivers")
    expiring_soon = run_query("""
        SELECT COUNT(*) AS n FROM food_listings
        WHERE date(Expiry_Date) BETWEEN date('now') AND date('now','+7 days')
    """)
    unclaimed_cnt = run_query("""
        SELECT COUNT(*) AS n FROM food_listings fl
        LEFT JOIN claims c ON fl.Food_ID = c.Food_ID WHERE c.Claim_ID IS NULL
    """)

    col1.metric("🏪 Providers",       total_providers["n"].iloc[0])
    col2.metric("🤝 Receivers",       total_recv["n"].iloc[0])
    col3.metric("🥘 Food Listings",   total_food["n"].iloc[0])
    col4.metric("✅ Claims Done",      completed_claims["n"].iloc[0])
    col5.metric("⚠️ Expiring Soon",   expiring_soon["n"].iloc[0])

    st.markdown("---")

    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("📍 Listings by City")
        city_data = run_query("""
            SELECT Location AS City, COUNT(*) AS Listings, SUM(Quantity) AS Total_Qty
            FROM food_listings GROUP BY Location ORDER BY Listings DESC
        """)
        if not city_data.empty:
            fig = px.bar(city_data, x="City", y="Listings",
                         color="Listings",
                         color_continuous_scale=["#B7E4C7","#2D6A4F"],
                         title="Food Listings per City")
            fig.update_layout(showlegend=False, plot_bgcolor="white",
                              paper_bgcolor="white", font_color="#1B4332")
            st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.subheader("🥗 Food Type Distribution")
        ft_data = run_query("""
            SELECT Food_Type, COUNT(*) AS Count FROM food_listings GROUP BY Food_Type
        """)
        if not ft_data.empty:
            fig2 = px.pie(ft_data, names="Food_Type", values="Count",
                          color_discrete_sequence=["#2D6A4F","#40916C","#74C69D"],
                          title="Vegetarian vs Non-Veg vs Vegan")
            fig2.update_layout(paper_bgcolor="white", font_color="#1B4332")
            st.plotly_chart(fig2, use_container_width=True)

    col_c, col_d = st.columns(2)

    with col_c:
        st.subheader("📊 Claim Status")
        status_data = run_query("""
            SELECT Status, COUNT(*) AS Count FROM claims GROUP BY Status
        """)
        if not status_data.empty:
            fig3 = px.pie(status_data, names="Status", values="Count", hole=0.45,
                          color_discrete_sequence=["#40916C","#F59E0B","#EF4444"],
                          title="Claims: Completed / Pending / Cancelled")
            fig3.update_layout(paper_bgcolor="white", font_color="#1B4332")
            st.plotly_chart(fig3, use_container_width=True)

    with col_d:
        st.subheader("🍽️ Meal Type Demand")
        meal_data = run_query("""
            SELECT fl.Meal_Type, COUNT(c.Claim_ID) AS Claims
            FROM food_listings fl LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
            GROUP BY fl.Meal_Type ORDER BY Claims DESC
        """)
        if not meal_data.empty:
            fig4 = px.bar(meal_data, x="Meal_Type", y="Claims",
                          color="Claims",
                          color_continuous_scale=["#B7E4C7","#1B4332"],
                          title="Claims per Meal Type")
            fig4.update_layout(showlegend=False, plot_bgcolor="white",
                               paper_bgcolor="white", font_color="#1B4332")
            st.plotly_chart(fig4, use_container_width=True)

    # Recent claims table
    st.subheader("🕐 Recent Claims (Last 10)")
    recent = run_query("""
        SELECT c.Claim_ID, fl.Food_Name, r.Name AS Receiver, fl.Location,
               c.Status, c.Timestamp
        FROM claims c
        JOIN food_listings fl ON c.Food_ID     = fl.Food_ID
        JOIN receivers      r  ON c.Receiver_ID = r.Receiver_ID
        ORDER BY c.Timestamp DESC LIMIT 10
    """)
    st.dataframe(recent, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════
# PAGE 2: FOOD LISTINGS
# ═══════════════════════════════════════════════
elif current == "listings":
    st.markdown("""
    <div class="page-header">
        <h2>📋 Food Listings</h2>
        <p>Browse and filter all available food donations.</p>
    </div>
    """, unsafe_allow_html=True)

    # Filters
    cities     = ["All"] + sorted(run_query("SELECT DISTINCT Location FROM food_listings")["Location"].tolist())
    ftypes     = ["All"] + sorted(run_query("SELECT DISTINCT Food_Type FROM food_listings")["Food_Type"].tolist())
    meal_types = ["All"] + sorted(run_query("SELECT DISTINCT Meal_Type FROM food_listings")["Meal_Type"].tolist())
    prov_types = ["All"] + sorted(run_query("SELECT DISTINCT Provider_Type FROM food_listings")["Provider_Type"].tolist())

    col1, col2, col3, col4 = st.columns(4)
    sel_city  = col1.selectbox("📍 City",         cities)
    sel_ft    = col2.selectbox("🥗 Food Type",    ftypes)
    sel_meal  = col3.selectbox("🍽️ Meal Type",    meal_types)
    sel_ptype = col4.selectbox("🏪 Provider Type", prov_types)

    where_clauses = []
    if sel_city  != "All": where_clauses.append(f"fl.Location = '{sel_city}'")
    if sel_ft    != "All": where_clauses.append(f"fl.Food_Type = '{sel_ft}'")
    if sel_meal  != "All": where_clauses.append(f"fl.Meal_Type = '{sel_meal}'")
    if sel_ptype != "All": where_clauses.append(f"fl.Provider_Type = '{sel_ptype}'")

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    data = run_query(f"""
        SELECT
            fl.Food_ID, fl.Food_Name, fl.Quantity, fl.Expiry_Date,
            fl.Food_Type, fl.Meal_Type, fl.Provider_Type, fl.Location,
            p.Name AS Provider_Name, p.Contact AS Provider_Contact
        FROM food_listings fl
        JOIN providers p ON fl.Provider_ID = p.Provider_ID
        {where_sql}
        ORDER BY fl.Expiry_Date ASC
    """)

    st.markdown(f"**{len(data)} listings found**")

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Total Listings",  len(data))
    col_m2.metric("Total Quantity",  int(data["Quantity"].sum()) if not data.empty else 0)
    col_m3.metric("Avg Quantity",    round(data["Quantity"].mean(), 1) if not data.empty else 0)

    st.dataframe(data, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════
# PAGE 3: SQL QUERY EXPLORER
# ═══════════════════════════════════════════════
elif current == "queries":
    st.markdown("""
    <div class="page-header">
        <h2>📊 SQL Query Explorer</h2>
        <p>Run all 15 analysis queries and explore results.</p>
    </div>
    """, unsafe_allow_html=True)

    query_name = st.selectbox("Select a Query", list(QUERIES.keys()))

    q = QUERIES[query_name]
    st.markdown(f'<div class="query-desc">📌 {q["desc"]}</div>', unsafe_allow_html=True)

    with st.expander("🔍 View SQL", expanded=False):
        st.code(q["sql"].strip(), language="sql")

    if st.button("▶️ Run Query"):
        df = run_query(q["sql"])
        if not df.empty:
            st.success(f"✅ {len(df)} rows returned")
            st.dataframe(df, use_container_width=True, hide_index=True)

            # Auto chart where sensible
            num_cols = df.select_dtypes(include="number").columns.tolist()
            str_cols = df.select_dtypes(include="object").columns.tolist()

            if len(num_cols) >= 1 and len(str_cols) >= 1 and len(df) <= 30:
                st.markdown("#### 📊 Auto Chart")
                fig = px.bar(df, x=str_cols[0], y=num_cols[0],
                             color_discrete_sequence=["#40916C"],
                             title=f"{query_name}")
                fig.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                                  font_color="#1B4332")
                st.plotly_chart(fig, use_container_width=True)

            csv = df.to_csv(index=False)
            st.download_button("⬇️ Download CSV", csv,
                               f"query_result.csv", "text/csv")
        else:
            st.warning("No results returned for this query.")

    st.markdown("---")
    st.subheader("📋 Run All 15 Queries at Once")
    if st.button("▶️ Run All Queries"):
        for qname, qdata in QUERIES.items():
            with st.expander(qname):
                df = run_query(qdata["sql"])
                st.markdown(f'<div class="query-desc">📌 {qdata["desc"]}</div>',
                            unsafe_allow_html=True)
                st.dataframe(df, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════
# PAGE 4: CRUD OPERATIONS
# ═══════════════════════════════════════════════
elif current == "crud":
    st.markdown("""
    <div class="page-header">
        <h2>✏️ CRUD Operations</h2>
        <p>Add, update, or delete food listings and claims.</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["➕ Add Listing", "✏️ Update Listing",
                                       "🗑️ Delete Listing", "📝 Manage Claims"])

    # ── ADD ──────────────────────────────────────
    with tab1:
        st.subheader("Add New Food Listing")
        with st.form("add_food_form"):
            c1, c2 = st.columns(2)
            food_name   = c1.text_input("Food Name")
            quantity    = c2.number_input("Quantity", min_value=1, value=10)
            expiry_date = c1.date_input("Expiry Date", min_value=date.today())
            food_type   = c2.selectbox("Food Type", ["Vegetarian","Non-Vegetarian","Vegan"])
            meal_type   = c1.selectbox("Meal Type", ["Breakfast","Lunch","Dinner","Snacks"])
            location    = c2.text_input("City / Location")

            # Provider selection
            providers_df = run_query("SELECT Provider_ID, Name, Type FROM providers ORDER BY Name")
            provider_map = {row["Name"]: row["Provider_ID"] for _, row in providers_df.iterrows()}
            sel_prov_name = st.selectbox("Provider", list(provider_map.keys()))
            prov_type_val = providers_df[providers_df["Name"] == sel_prov_name]["Type"].values[0]

            submitted = st.form_submit_button("✅ Add Food Listing")
            if submitted:
                if food_name and location:
                    prov_id = provider_map[sel_prov_name]
                    new_id  = run_query("SELECT MAX(Food_ID)+1 AS nid FROM food_listings")["nid"].iloc[0] or 1
                    ok = execute_write("""
                        INSERT INTO food_listings
                        (Food_ID, Food_Name, Quantity, Expiry_Date, Provider_ID,
                         Provider_Type, Location, Food_Type, Meal_Type)
                        VALUES (?,?,?,?,?,?,?,?,?)
                    """, (int(new_id), food_name, int(quantity),
                          str(expiry_date), int(prov_id), prov_type_val,
                          location, food_type, meal_type))
                    if ok:
                        st.success(f"✅ '{food_name}' added with Food_ID {new_id}")
                else:
                    st.warning("Please fill in Food Name and City.")

    # ── UPDATE ───────────────────────────────────
    with tab2:
        st.subheader("Update Existing Food Listing")
        food_df = run_query("SELECT Food_ID, Food_Name, Quantity, Location FROM food_listings ORDER BY Food_ID DESC")
        food_map = {f"{r['Food_ID']} — {r['Food_Name']} ({r['Location']})": r["Food_ID"]
                    for _, r in food_df.iterrows()}
        sel_food_label = st.selectbox("Select Food Listing", list(food_map.keys()))
        sel_food_id    = food_map[sel_food_label]

        current_row = run_query(f"SELECT * FROM food_listings WHERE Food_ID = {sel_food_id}")
        if not current_row.empty:
            r = current_row.iloc[0]
            with st.form("update_form"):
                c1, c2 = st.columns(2)
                new_qty  = c1.number_input("New Quantity", min_value=1, value=int(r["Quantity"]))
                new_name = c2.text_input("Food Name", value=r["Food_Name"])
                new_ft   = c1.selectbox("Food Type",
                                        ["Vegetarian","Non-Vegetarian","Vegan"],
                                        index=["Vegetarian","Non-Vegetarian","Vegan"].index(r["Food_Type"])
                                        if r["Food_Type"] in ["Vegetarian","Non-Vegetarian","Vegan"] else 0)
                new_mt   = c2.selectbox("Meal Type",
                                        ["Breakfast","Lunch","Dinner","Snacks"],
                                        index=["Breakfast","Lunch","Dinner","Snacks"].index(r["Meal_Type"])
                                        if r["Meal_Type"] in ["Breakfast","Lunch","Dinner","Snacks"] else 0)
                upd = st.form_submit_button("💾 Save Changes")
                if upd:
                    ok = execute_write("""
                        UPDATE food_listings
                        SET Food_Name=?, Quantity=?, Food_Type=?, Meal_Type=?
                        WHERE Food_ID=?
                    """, (new_name, int(new_qty), new_ft, new_mt, int(sel_food_id)))
                    if ok:
                        st.success(f"✅ Food_ID {sel_food_id} updated successfully!")

    # ── DELETE ───────────────────────────────────
    with tab3:
        st.subheader("Delete Food Listing")
        st.warning("⚠️ Deletion is permanent and cannot be undone.")
        food_df2 = run_query("SELECT Food_ID, Food_Name, Location, Quantity FROM food_listings ORDER BY Food_ID DESC")
        food_map2 = {f"{r['Food_ID']} — {r['Food_Name']} ({r['Location']}, Qty:{r['Quantity']})": r["Food_ID"]
                     for _, r in food_df2.iterrows()}
        sel_del_label = st.selectbox("Select Listing to Delete", list(food_map2.keys()))
        sel_del_id    = food_map2[sel_del_label]

        confirm = st.checkbox(f"I confirm I want to delete Food_ID {sel_del_id}")
        if st.button("🗑️ Delete") and confirm:
            execute_write("DELETE FROM claims WHERE Food_ID=?", (int(sel_del_id),))
            ok = execute_write("DELETE FROM food_listings WHERE Food_ID=?", (int(sel_del_id),))
            if ok:
                st.success(f"✅ Food_ID {sel_del_id} deleted.")

    # ── CLAIMS MANAGEMENT ────────────────────────
    with tab4:
        st.subheader("Add a New Claim")
        with st.form("add_claim_form"):
            food_df3 = run_query("SELECT Food_ID, Food_Name FROM food_listings ORDER BY Food_ID")
            recv_df3 = run_query("SELECT Receiver_ID, Name FROM receivers ORDER BY Name")

            food_map3 = {f"{r['Food_ID']} — {r['Food_Name']}": r["Food_ID"]
                         for _, r in food_df3.iterrows()}
            recv_map3 = {f"{r['Name']}": r["Receiver_ID"]
                         for _, r in recv_df3.iterrows()}

            sel_food3 = st.selectbox("Food Item",     list(food_map3.keys()))
            sel_recv3 = st.selectbox("Receiver",      list(recv_map3.keys()))
            status3   = st.selectbox("Status",        ["Pending","Completed","Cancelled"])

            if st.form_submit_button("✅ Add Claim"):
                fid = food_map3[sel_food3]
                rid = recv_map3[sel_recv3]
                new_cid = run_query("SELECT MAX(Claim_ID)+1 AS nid FROM claims")["nid"].iloc[0] or 1
                ts  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ok  = execute_write(
                    "INSERT INTO claims (Claim_ID,Food_ID,Receiver_ID,Status,Timestamp) VALUES (?,?,?,?,?)",
                    (int(new_cid), int(fid), int(rid), status3, ts)
                )
                if ok:
                    st.success(f"✅ Claim #{new_cid} created — Status: {status3}")

# ═══════════════════════════════════════════════
# PAGE 5: EDA & ANALYTICS
# ═══════════════════════════════════════════════
elif current == "eda":
    st.markdown("""
    <div class="page-header">
        <h2>📈 EDA & Analytics</h2>
        <p>Deep-dive into food wastage trends and distribution patterns.</p>
    </div>
    """, unsafe_allow_html=True)

    tab_a, tab_b, tab_c, tab_d = st.tabs(["🏙️ City Analysis", "🥘 Food Trends",
                                            "📦 Provider Analysis", "⚠️ Expiry Alerts"])

    # ── CITY ANALYSIS ──────────────────────────
    with tab_a:
        city_stat = run_query("""
            SELECT fl.Location AS City,
                   COUNT(DISTINCT fl.Food_ID)    AS Listings,
                   SUM(fl.Quantity)              AS Total_Quantity,
                   COUNT(DISTINCT fl.Provider_ID) AS Providers,
                   COUNT(c.Claim_ID)             AS Total_Claims
            FROM food_listings fl
            LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
            GROUP BY fl.Location ORDER BY Total_Quantity DESC
        """)

        fig_city = px.bar(city_stat, x="City", y=["Listings","Total_Claims"],
                          barmode="group",
                          color_discrete_map={"Listings":"#40916C","Total_Claims":"#F59E0B"},
                          title="Listings vs Claims per City")
        fig_city.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_color="#1B4332")
        st.plotly_chart(fig_city, use_container_width=True)

        fig_qty = px.bar(city_stat, x="City", y="Total_Quantity",
                         color="Total_Quantity",
                         color_continuous_scale=["#B7E4C7","#1B4332"],
                         title="Total Food Quantity Available per City")
        fig_qty.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_color="#1B4332")
        st.plotly_chart(fig_qty, use_container_width=True)
        st.dataframe(city_stat, use_container_width=True, hide_index=True)

    # ── FOOD TRENDS ─────────────────────────────
    with tab_b:
        c1, c2 = st.columns(2)

        food_type_data = run_query("""
            SELECT Food_Type, COUNT(*) AS Count, SUM(Quantity) AS Total_Qty
            FROM food_listings GROUP BY Food_Type
        """)
        fig_ft = px.pie(food_type_data, names="Food_Type", values="Total_Qty",
                        color_discrete_sequence=["#2D6A4F","#52B788","#B7E4C7"],
                        title="Food Type: Quantity Share")
        fig_ft.update_layout(paper_bgcolor="white", font_color="#1B4332")
        c1.plotly_chart(fig_ft, use_container_width=True)

        meal_claim = run_query("""
            SELECT fl.Meal_Type, COUNT(c.Claim_ID) AS Claims
            FROM food_listings fl
            LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
            GROUP BY fl.Meal_Type ORDER BY Claims DESC
        """)
        fig_mt = px.bar(meal_claim, x="Meal_Type", y="Claims",
                        color="Claims",
                        color_continuous_scale=["#B7E4C7","#1B4332"],
                        title="Claims by Meal Type")
        fig_mt.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_color="#1B4332")
        c2.plotly_chart(fig_mt, use_container_width=True)

        top_food = run_query("""
            SELECT fl.Food_Name, COUNT(c.Claim_ID) AS Claims
            FROM food_listings fl
            LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
            GROUP BY fl.Food_Name ORDER BY Claims DESC LIMIT 15
        """)
        fig_tf = px.bar(top_food, x="Claims", y="Food_Name", orientation="h",
                        color="Claims",
                        color_continuous_scale=["#B7E4C7","#1B4332"],
                        title="Top 15 Most Claimed Food Items")
        fig_tf.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_color="#1B4332")
        st.plotly_chart(fig_tf, use_container_width=True)

    # ── PROVIDER ANALYSIS ───────────────────────
    with tab_c:
        prov_contrib = run_query("""
            SELECT p.Type AS Provider_Type,
                   COUNT(DISTINCT p.Provider_ID) AS Providers,
                   SUM(fl.Quantity)              AS Total_Donated
            FROM food_listings fl
            JOIN providers p ON fl.Provider_ID = p.Provider_ID
            GROUP BY p.Type ORDER BY Total_Donated DESC
        """)
        fig_pc = px.bar(prov_contrib, x="Provider_Type", y="Total_Donated",
                        color="Total_Donated",
                        color_continuous_scale=["#B7E4C7","#1B4332"],
                        title="Total Donation by Provider Type")
        fig_pc.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_color="#1B4332")
        st.plotly_chart(fig_pc, use_container_width=True)

        claim_status = run_query("""
            SELECT Status, COUNT(*) AS Count FROM claims GROUP BY Status
        """)
        fig_cs = px.pie(claim_status, names="Status", values="Count", hole=0.4,
                        color_discrete_sequence=["#40916C","#F59E0B","#EF4444"],
                        title="Overall Claim Status Distribution")
        fig_cs.update_layout(paper_bgcolor="white", font_color="#1B4332")
        st.plotly_chart(fig_cs, use_container_width=True)

    # ── EXPIRY ALERTS ───────────────────────────
    with tab_d:
        st.subheader("⚠️ Food Expiry Monitoring")
        expiry_data = run_query("""
            SELECT
                fl.Food_Name, fl.Quantity, fl.Expiry_Date, fl.Location,
                fl.Food_Type, p.Name AS Provider, p.Contact,
                julianday(fl.Expiry_Date) - julianday('now') AS Days_Left
            FROM food_listings fl
            JOIN providers p ON fl.Provider_ID = p.Provider_ID
            ORDER BY Days_Left ASC
            LIMIT 50
        """)

        if not expiry_data.empty:
            expired_count  = len(expiry_data[expiry_data["Days_Left"] < 0])
            urgent_count   = len(expiry_data[(expiry_data["Days_Left"] >= 0) & (expiry_data["Days_Left"] <= 3)])
            soon_count     = len(expiry_data[(expiry_data["Days_Left"] > 3)  & (expiry_data["Days_Left"] <= 7)])

            c1, c2, c3 = st.columns(3)
            c1.metric("🔴 Expired",        expired_count)
            c2.metric("🟠 Expiring in 1-3 days", urgent_count)
            c3.metric("🟡 Expiring in 4-7 days", soon_count)

            fig_exp = px.histogram(expiry_data[expiry_data["Days_Left"] <= 30],
                                   x="Days_Left", nbins=15,
                                   color_discrete_sequence=["#40916C"],
                                   title="Distribution of Days Until Expiry (Next 30 days)")
            fig_exp.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_color="#1B4332")
            st.plotly_chart(fig_exp, use_container_width=True)

            st.markdown("**Full Expiry Table (Top 50)**")
            st.dataframe(expiry_data, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════
# PAGE 6: PROVIDER DIRECTORY
# ═══════════════════════════════════════════════
elif current == "directory":
    st.markdown("""
    <div class="page-header">
        <h2>📞 Provider & Receiver Directory</h2>
        <p>Contact details for all registered food providers and receivers.</p>
    </div>
    """, unsafe_allow_html=True)

    tab_p, tab_r = st.tabs(["🏪 Providers", "🤝 Receivers"])

    with tab_p:
        cities_p = ["All"] + sorted(run_query("SELECT DISTINCT City FROM providers")["City"].tolist())
        types_p  = ["All"] + sorted(run_query("SELECT DISTINCT Type FROM providers")["Type"].tolist())
        c1, c2 = st.columns(2)
        sel_cp = c1.selectbox("Filter by City",  cities_p, key="dp_city")
        sel_tp = c2.selectbox("Filter by Type",  types_p,  key="dp_type")

        where_p = []
        if sel_cp != "All": where_p.append(f"City = '{sel_cp}'")
        if sel_tp != "All": where_p.append(f"Type = '{sel_tp}'")
        where_p_sql = ("WHERE " + " AND ".join(where_p)) if where_p else ""

        prov_dir = run_query(f"SELECT * FROM providers {where_p_sql} ORDER BY City, Name")
        st.metric("Total Providers Shown", len(prov_dir))
        st.dataframe(prov_dir, use_container_width=True, hide_index=True)
        csv_p = prov_dir.to_csv(index=False)
        st.download_button("⬇️ Download Providers CSV", csv_p, "providers.csv", "text/csv")

    with tab_r:
        cities_r = ["All"] + sorted(run_query("SELECT DISTINCT City FROM receivers")["City"].tolist())
        types_r  = ["All"] + sorted(run_query("SELECT DISTINCT Type FROM receivers")["Type"].tolist())
        c1, c2 = st.columns(2)
        sel_cr = c1.selectbox("Filter by City", cities_r, key="dr_city")
        sel_tr = c2.selectbox("Filter by Type", types_r,  key="dr_type")

        where_r = []
        if sel_cr != "All": where_r.append(f"City = '{sel_cr}'")
        if sel_tr != "All": where_r.append(f"Type = '{sel_tr}'")
        where_r_sql = ("WHERE " + " AND ".join(where_r)) if where_r else ""

        recv_dir = run_query(f"SELECT * FROM receivers {where_r_sql} ORDER BY City, Name")
        st.metric("Total Receivers Shown", len(recv_dir))
        st.dataframe(recv_dir, use_container_width=True, hide_index=True)
        csv_r = recv_dir.to_csv(index=False)
        st.download_button("⬇️ Download Receivers CSV", csv_r, "receivers.csv", "text/csv")
