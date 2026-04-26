from flask import Flask, jsonify, request, send_file
import pandas as pd
from fpdf import FPDF
import os
from flask_cors import CORS

# ✅ Fix for macOS matplotlib issue
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

app = Flask(__name__)
CORS(app)

# ================= LOAD DATA =================
file_path = os.path.join(os.path.dirname(__file__), "../data/orders.csv")
df = pd.read_csv(file_path)
df['order_date'] = pd.to_datetime(df['order_date'])


# ================= API 1: KPIs =================
@app.route('/api/kpis')
def get_kpis():
    total_sales = float(df['total_price'].sum())
    total_orders = int(len(df))
    avg_order_value = total_sales / total_orders

    return jsonify({
        "total_sales": round(total_sales, 2),
        "total_orders": total_orders,
        "avg_order_value": round(avg_order_value, 2)
    })


# ================= API 2: Sales by Month =================
@app.route('/api/sales_by_month')
def sales_by_month():
    monthly = df.groupby(df['order_date'].dt.to_period('M'))['total_price'].sum()
    monthly = monthly.reset_index()

    monthly['order_date'] = monthly['order_date'].astype(str)
    monthly['total_price'] = monthly['total_price'].astype(float)

    return jsonify(monthly.to_dict(orient='records'))


# ================= API 3: Top Categories =================
@app.route('/api/top_categories')
def top_categories():
    top = df.groupby('product_category')['total_price'].sum().reset_index()
    return jsonify(top.to_dict(orient='records'))


# ================= API 4: Monthly Growth =================
@app.route('/api/monthly_growth')
def monthly_growth():
    monthly = df.groupby(df['order_date'].dt.to_period('M'))['total_price'].sum()
    monthly = monthly.pct_change().fillna(0) * 100
    monthly = monthly.reset_index()

    monthly['order_date'] = monthly['order_date'].astype(str)
    monthly['total_price'] = monthly['total_price'].astype(float)

    return jsonify(monthly.to_dict(orient='records'))


# ================= API 5: GENERATE REPORT =================
@app.route('/api/generate_report')
def generate_report():
    start = request.args.get('start')
    end = request.args.get('end')

    if not start or not end:
        return {"error": "Please select dates"}

    start = pd.to_datetime(start)
    end = pd.to_datetime(end)

    filtered = df[(df['order_date'] >= start) & (df['order_date'] <= end)]

    if filtered.empty:
        return {"error": "No data for selected range"}

    # ================= KPIs =================
    total_sales = float(filtered['total_price'].sum())
    total_orders = int(len(filtered))
    avg_order_value = total_sales / total_orders

    # Monthly trend
    monthly = filtered.groupby(filtered['order_date'].dt.to_period('M'))['total_price'].sum()
    monthly = monthly.sort_index()
    monthly.index = monthly.index.astype(str)

    # Growth
    growth = monthly.pct_change().fillna(0) * 100
    latest_growth = float(growth.iloc[-1])

    # Insights
    category = filtered.groupby('product_category')['total_price'].sum()
    top_category = category.idxmax()
    low_category = category.idxmin()

    best_month = monthly.idxmax()
    worst_month = monthly.idxmin()

    # ================= CHART =================
    reports_dir = os.path.join(os.path.dirname(__file__), "../reports")
    os.makedirs(reports_dir, exist_ok=True)

    chart_path = os.path.join(reports_dir, "sales_chart.png")

    plt.figure(figsize=(6, 3))
    plt.plot(monthly.index, monthly.values, marker='o')
    plt.title("Monthly Sales Trend")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()

    # ================= PDF =================
    pdf = FPDF()
    pdf.add_page()

    # HEADER
    pdf.set_fill_color(30, 144, 255)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 12, "E-Commerce BI Report", ln=True, align='C', fill=True)

    pdf.ln(4)

    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", size=10)
    pdf.cell(0, 6, f"Period: {start.date()} to {end.date()}", ln=True)

    pdf.ln(3)

    # EXECUTIVE SUMMARY
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Executive Summary", ln=True, fill=True)

    pdf.set_font("Arial", size=10)
    pdf.cell(0, 6, f"Total Sales: Rs. {round(total_sales, 2)}", ln=True)
    pdf.cell(0, 6, f"Total Orders: {total_orders}", ln=True)
    pdf.cell(0, 6, f"Avg Order Value: Rs. {round(avg_order_value, 2)}", ln=True)
    pdf.cell(0, 6, f"Monthly Growth: {round(latest_growth, 2)}%", ln=True)

    pdf.ln(3)

    # INSIGHTS
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "Insights", ln=True, fill=True)

    pdf.set_font("Arial", size=10)
    pdf.cell(0, 6, f"Top Category: {top_category}", ln=True)
    pdf.cell(0, 6, f"Lowest Category: {low_category}", ln=True)
    pdf.cell(0, 6, f"Best Month: {best_month}", ln=True)
    pdf.cell(0, 6, f"Worst Month: {worst_month}", ln=True)

    pdf.ln(4)

    # CHART
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 6, "Sales Trend Analysis", ln=True)

    pdf.ln(2)
    pdf.image(chart_path, x=15, w=180)

    # FOOTER
    pdf.ln(3)
    pdf.set_font("Arial", size=8)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 5, "Generated by BI Dashboard System", align='C')

    # SAVE
    report_path = os.path.join(reports_dir, "report.pdf")
    pdf.output(report_path)

    return send_file(report_path, as_attachment=True)


# ================= RUN SERVER =================
if __name__ == '__main__':
    app.run(debug=True)