import streamlit as st
import streamlit.components.v1 as components
import sys
import os
import plotly.graph_objects as go

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import run_query

def show():
    st.markdown("<h2 style='margin-top:0; padding-top:0;'>Forecasting</h2>", unsafe_allow_html=True)

    historical_query = """
        SELECT
            DATE(CREATED_AT)       AS order_date,
            ROUND(SUM(REVENUE), 2) AS daily_revenue
        FROM ECOMMERCE.MART.FACT_ORDERS
        WHERE DATE(CREATED_AT) >= DATEADD(DAY, -30, CURRENT_DATE)
        GROUP BY DATE(CREATED_AT)
        ORDER BY DATE(CREATED_AT) ASC
    """

    forecast_query = """
        SELECT
            DS         AS forecast_date,
            YHAT       AS predicted_revenue,
            YHAT_LOWER AS lower_bound,
            YHAT_UPPER AS upper_bound
        FROM ECOMMERCE.MART.FORECAST_REVENUE
        WHERE RUN_DATE = (SELECT MAX(RUN_DATE) FROM ECOMMERCE.MART.FORECAST_REVENUE)
        ORDER BY DS ASC
    """

    accuracy_query = """
        SELECT
            f.DS                            AS forecast_date,
            ROUND(CAST(f.YHAT AS FLOAT), 2) AS predicted_revenue,
            ROUND(SUM(o.REVENUE), 2)        AS actual_revenue
        FROM ECOMMERCE.MART.FORECAST_REVENUE f
        JOIN ECOMMERCE.MART.FACT_ORDERS o
            ON DATE(o.CREATED_AT) = f.DS
        WHERE f.DS < CURRENT_DATE
          AND f.RUN_DATE = DATEADD(DAY, -1, f.DS)
        GROUP BY f.DS, f.YHAT
        ORDER BY f.DS ASC
    """

    df_hist     = run_query(historical_query)
    df_forecast = run_query(forecast_query)
    df_accuracy = run_query(accuracy_query)

    fig = go.Figure()

    # Confidence interval shaded area
    # Smooth confidence interval with rolling average
    df_forecast["UPPER_SMOOTH"] = df_forecast["UPPER_BOUND"].astype(float).rolling(window=3, center=True, min_periods=1).mean()
    df_forecast["LOWER_SMOOTH"] = df_forecast["LOWER_BOUND"].astype(float).rolling(window=3, center=True, min_periods=1).mean()

    upper = df_forecast["UPPER_SMOOTH"].tolist()
    lower = df_forecast["LOWER_SMOOTH"].tolist()
    yhat  = df_forecast["PREDICTED_REVENUE"].astype(float).tolist()
    dates = df_forecast["FORECAST_DATE"].tolist()

    fig.add_trace(go.Scatter(
        x=dates + dates[::-1],
        y=upper + lower[::-1],
        fill="toself",
        fillcolor="rgba(216, 90, 48, 0.2)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Confidence interval",
        showlegend=True
    ))

    # Forecast line
    fig.add_trace(go.Scatter(
        x=dates,
        y=yhat,
        mode="lines",
        line=dict(color="#D85A30", width=2, dash="dash"),
        name="Forecast"
    ))

    # Historical actuals line
    fig.add_trace(go.Scatter(
        x=df_hist["ORDER_DATE"],
        y=df_hist["DAILY_REVENUE"],
        mode="lines",
        line=dict(color="#378ADD", width=2),
        name="Actual"
    ))

    # Forecast accuracy line — predicted vs actual for past forecast dates
    if len(df_accuracy) > 0:
        fig.add_trace(go.Scatter(
            x=df_accuracy["FORECAST_DATE"],
            y=df_accuracy["PREDICTED_REVENUE"].astype(float),
            mode="lines",
            line=dict(color="#1D9E75", width=2, dash="dot"),
            name="Past forecast",
            hovertemplate="Date: %{x}<br>Predicted: $%{y:,.0f}<extra></extra>"
        ))

    # Today vertical line
    import datetime
    today = datetime.date.today().isoformat()
    fig.add_vline(
        x=today,
        line_width=1,
        line_dash="solid",
        line_color="#555"
    )
    fig.add_annotation(
        x=today,
        y=1,
        yref="paper",
        text="Today",
        showarrow=False,
        font=dict(color="#aaa", size=12),
        xanchor="left",
        yanchor="bottom"
    )

    fig.update_layout(
        title="Revenue Forecast — Next 30 Days",
        paper_bgcolor="#111",
        plot_bgcolor="#111",
        font=dict(color="#aaa"),
        margin=dict(l=50, r=40, t=80, b=60),
        xaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False,
                   tickformat="%b %d"),
        yaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(color="#aaa"), bgcolor="rgba(0,0,0,0)"),
        showlegend=True,
        height=420
    )

    forecast_html = fig.to_html(full_html=False, include_plotlyjs="cdn",
                                config={"displayModeBar": False, "displaylogo": False})

    components.html(f"""
        <div style="background-color:#111; border-radius:12px; overflow:hidden; border:1px solid #333; padding:10px;">
            {forecast_html}
        </div>
    """, height=460)

    # --- Demand Forecast Chart ---
    demand_query = """
        SELECT
            PRODUCT_ID,
            DS                              AS forecast_date,
            ROUND(CAST(YHAT AS FLOAT), 2)  AS predicted_units
        FROM ECOMMERCE.MART.FORECAST_DEMAND
        ORDER BY DS ASC, PRODUCT_ID ASC
    """

    product_names_query = """
        SELECT PRODUCT_ID, PRODUCT_NAME
        FROM ECOMMERCE.MART.DIM_PRODUCTS
    """

    df_demand   = run_query(demand_query)
    df_products = run_query(product_names_query)

    df_demand = df_demand.merge(df_products, on="PRODUCT_ID", how="left")
    df_demand["SHORT_NAME"] = df_demand["PRODUCT_NAME"].apply(lambda x: " ".join(str(x).split()[:3]))

    df_demand_agg = df_demand.groupby("SHORT_NAME")["PREDICTED_UNITS"].sum().reset_index()
    df_demand_agg = df_demand_agg.sort_values("PREDICTED_UNITS", ascending=True)

    fig_demand = go.Figure(go.Bar(
        x=df_demand_agg["PREDICTED_UNITS"],
        y=df_demand_agg["SHORT_NAME"],
        orientation="h",
        marker_color="#1D9E75",
        customdata=df_demand_agg["SHORT_NAME"],
        hovertemplate="%{customdata}<br>Predicted Units: %{x:.0f}<extra></extra>"
    ))

    fig_demand.update_layout(
        title="Demand Forecast — Next 7 Days by Product",
        paper_bgcolor="#111",
        plot_bgcolor="#111",
        font=dict(color="#aaa"),
        margin=dict(l=20, r=40, t=60, b=40),
        xaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False, title_text="Predicted Units"),
        yaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False, automargin=True),
        showlegend=False,
        height=450
    )

    demand_html = fig_demand.to_html(full_html=False, include_plotlyjs="cdn",
                                     config={"displayModeBar": False, "displaylogo": False})

    components.html(f"""
        <div style="margin-top:20px; background-color:#111; border-radius:12px; overflow:hidden; border:1px solid #333; padding:10px;">
            {demand_html}
        </div>
    """, height=490)