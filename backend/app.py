
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import sqlite3
from pathlib import Path

# ==========================================
# GROCERY STORE SALES ANALYSIS
# FLASK BACKEND
# ==========================================

# Project directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Frontend directories
TEMPLATE_DIR = BASE_DIR / "frontend" / "templates"
STATIC_DIR = BASE_DIR / "frontend" / "static"

# Configure Flask
app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR),
    static_url_path="/static"
)

CORS(app)

# Database path
DB_PATH = BASE_DIR / "data" / "database" / "grocery_sales.db"
#==============================
# GROCERY STORE SALES ANALYSIS
# FLASK BACKEND
# ==========================================



# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# HELPER FUNCTION
# ==========================================

def fetch_all(query, params=()):

    connection = get_connection()

    try:
        cursor = connection.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def fetch_one(query, params=()):

    connection = get_connection()

    try:
        cursor = connection.execute(query, params)
        row = cursor.fetchone()

        return dict(row) if row else {}

    finally:
        connection.close()


# ==========================================
# HOME API
# ==========================================


# ==========================================
# HOME PAGE - FRONTEND DASHBOARD
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")



# ==========================================
# API 1: DASHBOARD STATISTICS
# ==========================================

@app.route("/api/summary")
def summary():

    query = """
        SELECT
            ROUND(SUM(revenue), 2) AS total_revenue,
            SUM(units_sold) AS total_units_sold,
            COUNT(*) AS total_records,
            COUNT(DISTINCT sku) AS total_products,
            COUNT(DISTINCT category) AS total_categories,
            ROUND(AVG(revenue), 2) AS average_revenue
        FROM sales
    """

    result = fetch_one(query)

    return jsonify(result)


# ==========================================
# API 2: MONTHLY REVENUE
# ==========================================

@app.route("/api/monthly-revenue")
def monthly_revenue():

    query = """
        SELECT
            year,
            month,
            month_name,
            ROUND(SUM(revenue), 2) AS revenue
        FROM sales
        GROUP BY year, month, month_name
        ORDER BY year, month
    """

    return jsonify(fetch_all(query))


# ==========================================
# API 3: CATEGORY REVENUE
# ==========================================

@app.route("/api/category-revenue")
def category_revenue():

    query = """
        SELECT
            category,
            ROUND(SUM(revenue), 2) AS revenue,
            SUM(units_sold) AS units_sold
        FROM sales
        GROUP BY category
        ORDER BY revenue DESC
    """

    return jsonify(fetch_all(query))


# ==========================================
# API 4: TOP SELLING PRODUCTS
# ==========================================

@app.route("/api/top-products")
def top_products():

    query = """
        SELECT
            sku,
            brand,
            category,
            SUM(units_sold) AS units_sold,
            ROUND(SUM(revenue), 2) AS revenue
        FROM sales
        GROUP BY sku, brand, category
        ORDER BY units_sold DESC
        LIMIT 10
    """

    return jsonify(fetch_all(query))


# ==========================================
# API 5: INVENTORY ANALYSIS
# ==========================================

@app.route("/api/inventory")
def inventory():

    query = """
        SELECT
            category,
            ROUND(AVG(stock_available), 2) AS average_stock,
            MIN(stock_available) AS minimum_stock,
            MAX(stock_available) AS maximum_stock
        FROM sales
        GROUP BY category
        ORDER BY average_stock ASC
    """

    return jsonify(fetch_all(query))


# ==========================================
# API 6: PROMOTION ANALYSIS
# ==========================================

@app.route("/api/promotions")
def promotions():

    query = """
        SELECT
            CASE
                WHEN CAST(promotion_flag AS INTEGER) = 1
                THEN 'Promotion'
                ELSE 'No Promotion'
            END AS promotion_status,

            COUNT(*) AS total_records,
            SUM(units_sold) AS units_sold,
            ROUND(AVG(units_sold), 2) AS average_units_sold,
            ROUND(SUM(revenue), 2) AS revenue

        FROM sales
        GROUP BY CAST(promotion_flag AS INTEGER)
        ORDER BY promotion_status
    """

    return jsonify(fetch_all(query))


# ==========================================
# API 7: REGIONAL PERFORMANCE
# ==========================================

@app.route("/api/regions")
def regions():

    query = """
        SELECT
            region,
            ROUND(SUM(revenue), 2) AS revenue,
            SUM(units_sold) AS units_sold
        FROM sales
        GROUP BY region
        ORDER BY revenue DESC
    """

    return jsonify(fetch_all(query))


# ==========================================
# API 8: SALES CHANNEL ANALYSIS
# ==========================================

@app.route("/api/channels")
def channels():

    query = """
        SELECT
            channel,
            ROUND(SUM(revenue), 2) AS revenue,
            SUM(units_sold) AS units_sold
        FROM sales
        GROUP BY channel
        ORDER BY revenue DESC
    """

    return jsonify(fetch_all(query))


# ==========================================
# API 9: WEEKDAY SALES
# ==========================================

@app.route("/api/weekday-sales")
def weekday_sales():

    query = """
        SELECT
            day_name,
            SUM(units_sold) AS units_sold,
            ROUND(SUM(revenue), 2) AS revenue
        FROM sales
        GROUP BY day_of_week, day_name
        ORDER BY day_of_week
    """

    return jsonify(fetch_all(query))


# ==========================================
# API 10: RECENT SALES RECORDS
# ==========================================

@app.route("/api/sales")
def sales_records():

    try:
        limit = int(request.args.get("limit", 20))

        if not 1 <= limit <= 100:
            return jsonify({
                "error": "Limit must be between 1 and 100"
            }), 400

    except ValueError:
        return jsonify({
            "error": "Invalid limit"
        }), 400

    query = """
        SELECT
            date,
            sku,
            brand,
            category,
            channel,
            region,
            units_sold,
            price_unit,
            revenue
        FROM sales
        ORDER BY date DESC
        LIMIT ?
    """

    return jsonify(fetch_all(query, (limit,)))


# ==========================================
# API 11: SEARCH PRODUCTS
# ==========================================

@app.route("/api/search")
def search_products():

    keyword = request.args.get("q", "").strip()

    if not keyword or len(keyword) > 100:
        return jsonify({
            "error": "Enter a search term of up to 100 characters"
        }), 400

    query = """
        SELECT
            sku,
            brand,
            category,
            SUM(units_sold) AS units_sold,
            ROUND(SUM(revenue), 2) AS revenue
        FROM sales
        WHERE sku LIKE ? OR brand LIKE ?
        GROUP BY sku, brand, category
        ORDER BY units_sold DESC
        LIMIT 20
    """

    search_term = f"%{keyword}%"

    return jsonify(
        fetch_all(query, (search_term, search_term))
    )


# ==========================================
# RUN FLASK SERVER
# ==========================================

if __name__ == "__main__":

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    print("=" * 55)
    print("GROCERY STORE SALES ANALYSIS")
    print("FLASK BACKEND STARTED")
    print("=" * 55)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
