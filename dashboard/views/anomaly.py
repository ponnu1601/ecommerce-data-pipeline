import streamlit as st
import streamlit.components.v1 as components
import sys
import os
import plotly.graph_objects as go

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import run_query

def show():
    st.markdown("<h2 style='margin-top:0; padding-top:0;'>Anomaly Monitor</h2>", unsafe_allow_html=True)

    daily_query = """
        SELECT
            DATE(CREATED_AT)              AS order_date,
            COUNT(DISTINCT ORDER_ID)      AS order_count,
            ROUND(SUM(REVENUE), 2)        AS daily_revenue
        FROM ECOMMERCE.MART.FACT_ORDERS
        WHERE DATE(CREATED_AT) >= DATEADD(DAY, -30, CURRENT_DATE)
        GROUP BY DATE(CREATED_AT)
        ORDER BY DATE(CREATED_AT) ASC
    """

    anomaly_query = """
        SELECT ANOMALY_DATE
        FROM ECOMMERCE.MART.ANOMALY_LOG
    """

    df_daily   = run_query(daily_query)
    df_anomaly = run_query(anomaly_query)

    anomaly_dates = set(df_anomaly["ANOMALY_DATE"].astype(str).tolist())

    colors = [
        "#E24B4A" if str(d) in anomaly_dates else "#378ADD"
        for d in df_daily["ORDER_DATE"]
    ]

    fig = go.Figure(go.Bar(
        x=df_daily["ORDER_DATE"],
        y=df_daily["ORDER_COUNT"],
        marker_color=colors,
        hovertemplate="Date: %{x}<br>Orders: %{y}<extra></extra>"
    ))

    fig.update_layout(
        title="Daily Order Volume (Last 30 Days) — Anomalies in Red",
        paper_bgcolor="#111",
        plot_bgcolor="#111",
        font=dict(color="#aaa"),
        margin=dict(l=50, r=40, t=60, b=40),
        xaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False, tickformat="%b %d"),
        yaxis=dict(showgrid=False, color="#aaa", showline=False, zeroline=False, title_text="Orders"),
        showlegend=False,
        height=400
    )

    chart_html = fig.to_html(full_html=False, include_plotlyjs="cdn",
                             config={"displayModeBar": False, "displaylogo": False})

    components.html(f"""
        <div style="background-color:#111; border-radius:12px; overflow:hidden; border:1px solid #333; padding:10px;">
            {chart_html}
        </div>
    """, height=440)

    # --- Anomaly Log Table ---
    log_query = """
        SELECT
            ANOMALY_DATE    AS date,
            METRIC          AS metric,
            ACTUAL_VALUE    AS actual_value,
            SEVERITY        AS severity
        FROM ECOMMERCE.MART.ANOMALY_LOG
        ORDER BY ANOMALY_DATE DESC
    """

    df_log = run_query(log_query)

    if len(df_log) == 0:
        st.markdown("<p style='color:#aaa; margin-top:20px'>No anomalies detected.</p>", unsafe_allow_html=True)
    else:
        def severity_badge(severity):
            s = str(severity).lower()
            if s == "high":
                bg, color = "#f5c6c6", "#a94442"
            elif s == "medium":
                bg, color = "#fde8c8", "#a0621a"
            else:
                bg, color = "#c8f0dc", "#1a6640"
            return f"""<span style="background-color:{bg}; color:{color}; padding:3px 12px; border-radius:12px; font-size:12px; font-weight:600;">{severity}</span>"""

        def format_value(metric, value):
            if "revenue" in str(metric).lower():
                return f"${float(value):,.2f}"
            else:
                return f"{int(float(value))} orders"

        rows_html = ""
        for _, row in df_log.iterrows():
            rows_html += f"""
                <tr style="border-bottom:1px solid #222;">
                    <td style="padding:12px 16px; color:#fff; font-size:13px;">{row['DATE']}</td>
                    <td style="padding:12px 16px; color:#fff; font-size:13px;">{row['METRIC']}</td>
                    <td style="padding:12px 16px; color:#fff; font-size:13px;">{format_value(row['METRIC'], row['ACTUAL_VALUE'])}</td>
                    <td style="padding:12px 16px;">{severity_badge(row['SEVERITY'])}</td>
                </tr>
            """

        table_html = f"""
            <div style="margin-top:20px; background-color:#111; border-radius:12px; border:1px solid #333; overflow:hidden;">
                <table style="width:100%; border-collapse:collapse;">
                    <thead>
                        <tr style="border-bottom:1px solid #333;">
                            <th style="padding:12px 16px; color:#aaa; font-size:13px; font-weight:500; text-align:left;">Date</th>
                            <th style="padding:12px 16px; color:#aaa; font-size:13px; font-weight:500; text-align:left;">Metric</th>
                            <th style="padding:12px 16px; color:#aaa; font-size:13px; font-weight:500; text-align:left;">Actual Value</th>
                            <th style="padding:12px 16px; color:#aaa; font-size:13px; font-weight:500; text-align:left;">Severity</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>
            </div>
        """

        components.html(table_html, height=60 + len(df_log) * 55)