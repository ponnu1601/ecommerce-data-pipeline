import streamlit as st
import streamlit.components.v1 as components
import sys
import os
import plotly.graph_objects as go

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import run_query

def show():
    st.markdown("<h2 style='margin-top:0; padding-top:0;'>Summary</h2>", unsafe_allow_html=True)

    kpi_query = """
        SELECT
            ROUND(SUM(REVENUE), 2)        AS total_revenue,
            COUNT(DISTINCT ORDER_ID)      AS total_orders,
            ROUND(AVG(REVENUE), 2)        AS avg_order_value
        FROM ECOMMERCE.MART.FACT_ORDERS
    """

    week_query = """
        SELECT
            ROUND(SUM(CASE WHEN DATE(CREATED_AT) >= DATEADD(DAY, -7, CURRENT_DATE) THEN REVENUE ELSE 0 END), 2) AS this_week_revenue,
            ROUND(SUM(CASE WHEN DATE(CREATED_AT) >= DATEADD(DAY, -14, CURRENT_DATE)
                           AND DATE(CREATED_AT) < DATEADD(DAY, -7, CURRENT_DATE) THEN REVENUE ELSE 0 END), 2) AS last_week_revenue,
            COUNT(DISTINCT CASE WHEN DATE(CREATED_AT) >= DATEADD(DAY, -7, CURRENT_DATE) THEN ORDER_ID END) AS this_week_orders,
            COUNT(DISTINCT CASE WHEN DATE(CREATED_AT) >= DATEADD(DAY, -14, CURRENT_DATE)
                           AND DATE(CREATED_AT) < DATEADD(DAY, -7, CURRENT_DATE) THEN ORDER_ID END) AS last_week_orders,
            ROUND(AVG(CASE WHEN DATE(CREATED_AT) >= DATEADD(DAY, -7, CURRENT_DATE) THEN REVENUE END), 2) AS this_week_avg,
            ROUND(AVG(CASE WHEN DATE(CREATED_AT) >= DATEADD(DAY, -14, CURRENT_DATE)
                           AND DATE(CREATED_AT) < DATEADD(DAY, -7, CURRENT_DATE) THEN REVENUE END), 2) AS last_week_avg
        FROM ECOMMERCE.MART.FACT_ORDERS
    """

    trend_query = """
        SELECT
            DATE(CREATED_AT)       AS order_date,
            ROUND(SUM(REVENUE), 2) AS daily_revenue
        FROM ECOMMERCE.MART.FACT_ORDERS
        WHERE DATE(CREATED_AT) >= DATEADD(DAY, -30, CURRENT_DATE)
        GROUP BY DATE(CREATED_AT)
        ORDER BY DATE(CREATED_AT) ASC
    """

    category_query = """
        SELECT
            CATEGORY,
            ROUND(SUM(REVENUE), 2) AS total_revenue
        FROM ECOMMERCE.MART.FACT_ORDERS
        GROUP BY CATEGORY
        ORDER BY total_revenue ASC
        LIMIT 5
    """

    products_query = """
        SELECT
            PRODUCT_NAME,
            SUM(QUANTITY) AS total_quantity
        FROM ECOMMERCE.MART.FACT_ORDERS
        GROUP BY PRODUCT_NAME
        ORDER BY total_quantity ASC
        LIMIT 10
    """

    customers_query = """
        SELECT
            CUSTOMER_NAME,
            COUNT(DISTINCT ORDER_ID)   AS total_orders,
            ROUND(SUM(REVENUE), 2)     AS total_revenue
        FROM ECOMMERCE.MART.FACT_ORDERS
        GROUP BY CUSTOMER_NAME
        ORDER BY total_orders DESC
        LIMIT 10
    """

    df_kpi       = run_query(kpi_query)
    df_week      = run_query(week_query)
    df_trend     = run_query(trend_query)
    df_category  = run_query(category_query)
    df_products  = run_query(products_query)
    df_customers = run_query(customers_query)

    total_revenue   = df_kpi["TOTAL_REVENUE"].iloc[0]
    total_orders    = df_kpi["TOTAL_ORDERS"].iloc[0]
    avg_order_value = df_kpi["AVG_ORDER_VALUE"].iloc[0]
    this_week_rev   = df_week["THIS_WEEK_REVENUE"].iloc[0]
    last_week_rev   = df_week["LAST_WEEK_REVENUE"].iloc[0]
    this_week_ord   = df_week["THIS_WEEK_ORDERS"].iloc[0]
    last_week_ord   = df_week["LAST_WEEK_ORDERS"].iloc[0]
    this_week_avg   = df_week["THIS_WEEK_AVG"].iloc[0]
    last_week_avg   = df_week["LAST_WEEK_AVG"].iloc[0]

    def pct_change(current, previous):
        if not previous or previous == 0:
            return 0
        return round((current - previous) / previous * 100, 1)

    rev_change = pct_change(this_week_rev, last_week_rev)
    ord_change = pct_change(this_week_ord, last_week_ord)
    avg_change = pct_change(this_week_avg, last_week_avg)

    rev_arrow = "▲" if rev_change >= 0 else "▼"
    ord_arrow = "▲" if ord_change >= 0 else "▼"
    avg_arrow = "▲" if avg_change >= 0 else "▼"

    rev_color = "#1D9E75" if rev_change >= 0 else "#E05252"
    ord_color = "#1D9E75" if ord_change >= 0 else "#E05252"
    avg_color = "#1D9E75" if avg_change >= 0 else "#E05252"

    # --- KPI Cards ---
    st.markdown(f"""
        <div style="display:flex; gap:100px; margin-bottom:40px; margin-left:50px; margin-right:50px; margin-top:20px;">
            <div class="kpi-card" style="width:260px; background-color:#111; border-radius:10px; padding:18px 20px; border:1px solid #333;">
                <p style="color:#aaa; font-size:20px; margin:0">Total Revenue</p>
                <p style="color:#fff; font-size:30px; font-weight:600; margin:4px 0 0 0">${total_revenue:,.2f}</p>
                <p style="color:{rev_color}; font-size:20px; margin:4px 0 0 0">{rev_arrow} {abs(rev_change)}% vs last week</p>
            </div>
            <div class="kpi-card" style="width:260px; background-color:#111; border-radius:10px; padding:18px 20px; border:1px solid #333;">
                <p style="color:#aaa; font-size:20px; margin:0">Total Orders</p>
                <p style="color:#fff; font-size:30px; font-weight:600; margin:4px 0 0 0">{total_orders:,}</p>
                <p style="color:{ord_color}; font-size:20px; margin:4px 0 0 0">{ord_arrow} {abs(ord_change)}% vs last week</p>
            </div>
            <div class="kpi-card" style="width:260px; background-color:#111; border-radius:10px; padding:18px 20px; border:1px solid #333;">
                <p style="color:#aaa; font-size:20px; margin:0">Avg Order Value</p>
                <p style="color:#fff; font-size:30px; font-weight:600; margin:4px 0 0 0">${avg_order_value:,.2f}</p>
                <p style="color:{avg_color}; font-size:20px; margin:4px 0 0 0">{avg_arrow} {abs(avg_change)}% vs last week</p>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # --- Revenue Trend Chart ---
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(
        x=df_trend["ORDER_DATE"],
        y=df_trend["DAILY_REVENUE"],
        mode="lines",
        fill="tozeroy",
        line=dict(color="#378ADD", width=2),
        fillcolor="rgba(55, 138, 221, 0.15)",
        name="Revenue"
    ))
    fig_trend.update_layout(
        title="Revenue Trend (Last 30 Days)",
        paper_bgcolor="#111",
        plot_bgcolor="#111",
        font=dict(color="#aaa"),
        margin=dict(l=50, r=40, t=50, b=40),
        xaxis=dict(showgrid=False, color="#aaa", tickformat="%b %d",
                   title_text=str(df_trend["ORDER_DATE"].iloc[0].year),
                   showline=False, zeroline=False, automargin=True),
        yaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False, zerolinecolor="#111"),
        showlegend=False,
        height=380,
        width=620
    )

    # --- Revenue by Category Chart ---
    fig_cat = go.Figure(go.Bar(
        x=df_category["TOTAL_REVENUE"],
        y=df_category["CATEGORY"],
        orientation="h",
        marker_color=["#D4537E", "#D85A30", "#7F77DD", "#1D9E75", "#378ADD"]
    ))
    fig_cat.update_layout(
        title="Revenue by Category",
        paper_bgcolor="#111",
        plot_bgcolor="#111",
        font=dict(color="#aaa"),
        margin=dict(l=20, r=20, t=50, b=40),
        xaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False, title_text="Total Revenue"),
        yaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False, automargin=True),
        showlegend=False,
        height=380
    )

    trend_html = fig_trend.to_html(full_html=False, include_plotlyjs="cdn", config={"displayModeBar": False, "displaylogo": False})
    cat_html   = fig_cat.to_html(full_html=False, include_plotlyjs=False, config={"displayModeBar": False, "displaylogo": False})

    components.html(f"""
        <div style="display:flex; gap:20px;">
            <div style="width:630px; background-color:#111; border-radius:12px; overflow:hidden; border:1px solid #333;">{trend_html}</div>
            <div style="width:450px; background-color:#111; border-radius:12px; overflow:hidden; border:1px solid #333;">{cat_html}</div>
        </div>
    """, height=400)

    # --- Top 10 Products + Customers Table side by side ---
    df_products["SHORT_NAME"] = df_products["PRODUCT_NAME"].apply(lambda x: " ".join(x.split()[:3]))

    fig_products = go.Figure(go.Bar(
        x=df_products["TOTAL_QUANTITY"],
        y=df_products["SHORT_NAME"],
        orientation="h",
        marker_color="#378ADD",
        customdata=df_products["PRODUCT_NAME"],
        hovertemplate="%{customdata}<br>Units Sold: %{x}<extra></extra>"
    ))
    fig_products.update_layout(
        title="Top 10 Products by Quantity Sold",
        paper_bgcolor="#111",
        plot_bgcolor="#111",
        font=dict(color="#aaa"),
        margin=dict(l=20, r=40, t=50, b=40),
        xaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False, title_text="Units Sold"),
        yaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False, automargin=True),
        showlegend=False,
        height=380
    )

    fig_customers = go.Figure(go.Table(
        columnwidth=[150, 80, 120],
        header=dict(
            values=["Customer", "Orders", "Revenue"],
            fill_color="#111",
            font=dict(color="#aaa", size=14),
            line_color="#333",
            align="left",
            height=35
        ),
        cells=dict(
            values=[
                df_customers["CUSTOMER_NAME"],
                df_customers["TOTAL_ORDERS"],
                df_customers["TOTAL_REVENUE"].apply(lambda x: f"${x:,.2f}")
            ],
            fill_color="#111",
            font=dict(color="#fff", size=13),
            line_color="#333",
            align="left",
            height=30
        )
    ))
    fig_customers.update_layout(
        title=dict(text="Most Frequent Customers", font=dict(color="#aaa")),
        paper_bgcolor="#111",
        margin=dict(l=0, r=0, t=50, b=0),
        height=380
    )

    products_html  = fig_products.to_html(full_html=False, include_plotlyjs="cdn", config={"displayModeBar": False, "displaylogo": False})
    customers_html = fig_customers.to_html(full_html=False, include_plotlyjs=False, config={"displayModeBar": False, "displaylogo": False})

    components.html(f"""
        <div style="display:flex; gap:20px; margin-top:20px;">
            <div style="width:620px; background-color:#111; border-radius:12px; overflow:hidden; border:1px solid #333;">{products_html}</div>
            <div style="width:450px; background-color:#111; border-radius:12px; overflow:hidden; border:1px solid #333;">{customers_html}</div>
        </div>
    """, height=400)