"""
queries.py
All 15 SQL queries for the Food Wastage Management System.
"""

QUERIES = {
    "Q1 — Providers & Receivers per City": {
        "sql": """
            SELECT
                p.City,
                COUNT(DISTINCT p.Provider_ID) AS Total_Providers,
                COUNT(DISTINCT r.Receiver_ID) AS Total_Receivers
            FROM providers p
            LEFT JOIN receivers r ON p.City = r.City
            GROUP BY p.City
            ORDER BY Total_Providers DESC
        """,
        "desc": "Shows how many food providers and receivers exist in each city."
    },

    "Q2 — Provider Type Contributing Most Food": {
        "sql": """
            SELECT
                fl.Provider_Type,
                SUM(fl.Quantity) AS Total_Quantity
            FROM food_listings fl
            GROUP BY fl.Provider_Type
            ORDER BY Total_Quantity DESC
        """,
        "desc": "Which category of provider (Restaurant, Hotel, etc.) donates the most food."
    },

    "Q3 — Contact Info of All Food Providers": {
        "sql": """
            SELECT
                Name,
                Type,
                City,
                Address,
                Contact
            FROM providers
            ORDER BY City, Name
        """,
        "desc": "Full contact directory of all registered food providers."
    },

    "Q4 — Top 10 Receivers by Claims Made": {
        "sql": """
            SELECT
                r.Name,
                r.Type,
                r.City,
                COUNT(c.Claim_ID) AS Total_Claims
            FROM claims c
            JOIN receivers r ON c.Receiver_ID = r.Receiver_ID
            GROUP BY r.Receiver_ID, r.Name, r.Type, r.City
            ORDER BY Total_Claims DESC
            LIMIT 10
        """,
        "desc": "Receivers who have claimed the most food items."
    },

    "Q5 — Total Quantity of Food Available": {
        "sql": """
            SELECT
                SUM(Quantity)     AS Total_Available,
                COUNT(Food_ID)    AS Total_Listings,
                AVG(Quantity)     AS Avg_Per_Listing,
                MAX(Quantity)     AS Max_Single_Listing,
                MIN(Quantity)     AS Min_Single_Listing
            FROM food_listings
        """,
        "desc": "Overall food availability statistics across all listings."
    },

    "Q6 — City with Highest Number of Food Listings": {
        "sql": """
            SELECT
                Location AS City,
                COUNT(Food_ID)   AS Total_Listings,
                SUM(Quantity)    AS Total_Quantity
            FROM food_listings
            GROUP BY Location
            ORDER BY Total_Listings DESC
        """,
        "desc": "Cities ranked by number of active food listings."
    },

    "Q7 — Most Commonly Available Food Types": {
        "sql": """
            SELECT
                Food_Type,
                COUNT(Food_ID) AS Listing_Count,
                SUM(Quantity)  AS Total_Quantity
            FROM food_listings
            GROUP BY Food_Type
            ORDER BY Listing_Count DESC
        """,
        "desc": "Distribution between Vegetarian, Non-Vegetarian, and Vegan food."
    },

    "Q8 — Number of Claims per Food Item": {
        "sql": """
            SELECT
                fl.Food_Name,
                fl.Food_Type,
                fl.Meal_Type,
                COUNT(c.Claim_ID) AS Total_Claims
            FROM food_listings fl
            LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
            GROUP BY fl.Food_Name, fl.Food_Type, fl.Meal_Type
            ORDER BY Total_Claims DESC
            LIMIT 20
        """,
        "desc": "Which food items are claimed most frequently."
    },

    "Q9 — Providers with Most Successful (Completed) Claims": {
        "sql": """
            SELECT
                p.Name AS Provider_Name,
                p.Type AS Provider_Type,
                p.City,
                COUNT(c.Claim_ID) AS Completed_Claims
            FROM claims c
            JOIN food_listings fl ON c.Food_ID    = fl.Food_ID
            JOIN providers     p  ON fl.Provider_ID = p.Provider_ID
            WHERE c.Status = 'Completed'
            GROUP BY p.Provider_ID, p.Name, p.Type, p.City
            ORDER BY Completed_Claims DESC
            LIMIT 10
        """,
        "desc": "Top providers by number of successfully completed food donations."
    },

    "Q10 — Claim Status Breakdown (%)": {
        "sql": """
            SELECT
                Status,
                COUNT(*) AS Count,
                ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims), 2) AS Percentage
            FROM claims
            GROUP BY Status
            ORDER BY Count DESC
        """,
        "desc": "Percentage of claims that are Completed vs Pending vs Cancelled."
    },

    "Q11 — Average Food Quantity Claimed per Receiver": {
        "sql": """
            SELECT
                r.Name,
                r.Type,
                r.City,
                COUNT(c.Claim_ID)    AS Total_Claims,
                ROUND(AVG(fl.Quantity), 1) AS Avg_Qty_Per_Claim
            FROM claims c
            JOIN receivers     r  ON c.Receiver_ID  = r.Receiver_ID
            JOIN food_listings fl ON c.Food_ID       = fl.Food_ID
            GROUP BY r.Receiver_ID, r.Name, r.Type, r.City
            ORDER BY Avg_Qty_Per_Claim DESC
            LIMIT 15
        """,
        "desc": "Average quantity of food each receiver gets per claim."
    },

    "Q12 — Most Claimed Meal Type": {
        "sql": """
            SELECT
                fl.Meal_Type,
                COUNT(c.Claim_ID) AS Total_Claims,
                SUM(fl.Quantity)  AS Total_Quantity_Claimed
            FROM claims c
            JOIN food_listings fl ON c.Food_ID = fl.Food_ID
            GROUP BY fl.Meal_Type
            ORDER BY Total_Claims DESC
        """,
        "desc": "Which meal type (Breakfast/Lunch/Dinner/Snacks) gets claimed the most."
    },

    "Q13 — Total Food Donated by Each Provider": {
        "sql": """
            SELECT
                p.Name AS Provider_Name,
                p.Type,
                p.City,
                COUNT(fl.Food_ID)  AS Total_Listings,
                SUM(fl.Quantity)   AS Total_Donated
            FROM food_listings fl
            JOIN providers p ON fl.Provider_ID = p.Provider_ID
            GROUP BY p.Provider_ID, p.Name, p.Type, p.City
            ORDER BY Total_Donated DESC
            LIMIT 15
        """,
        "desc": "Ranks providers by total food quantity they've listed for donation."
    },

    "Q14 — Food Expiring in the Next 7 Days": {
        "sql": """
            SELECT
                fl.Food_Name,
                fl.Quantity,
                fl.Expiry_Date,
                fl.Location,
                fl.Food_Type,
                fl.Meal_Type,
                p.Name    AS Provider_Name,
                p.Contact AS Provider_Contact
            FROM food_listings fl
            JOIN providers p ON fl.Provider_ID = p.Provider_ID
            WHERE date(fl.Expiry_Date) BETWEEN date('now') AND date('now', '+7 days')
            ORDER BY fl.Expiry_Date ASC
        """,
        "desc": "Urgent: food items approaching expiry that need to be claimed soon."
    },

    "Q15 — Unclaimed Food Listings": {
        "sql": """
            SELECT
                fl.Food_ID,
                fl.Food_Name,
                fl.Quantity,
                fl.Expiry_Date,
                fl.Location,
                fl.Food_Type,
                p.Name    AS Provider_Name,
                p.Contact AS Provider_Contact
            FROM food_listings fl
            JOIN providers p ON fl.Provider_ID = p.Provider_ID
            LEFT JOIN claims c ON fl.Food_ID = c.Food_ID
            WHERE c.Claim_ID IS NULL
            ORDER BY fl.Expiry_Date ASC
        """,
        "desc": "Food listings that have never been claimed — immediate redistribution opportunity."
    },
}
