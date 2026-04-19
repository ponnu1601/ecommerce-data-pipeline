import streamlit as st
import streamlit.components.v1 as components
import sys
import os
from groq import Groq
import re

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db import run_query

SYSTEM_PROMPT = """
You are an AI data assistant for an e-commerce business dashboard. You help business users answer questions about their data by writing and executing SQL queries against a Snowflake database.

## Database Schema

### ECOMMERCE.MART.FACT_ORDERS
- ORDER_ID, USER_ID, PRODUCT_ID, QUANTITY, UNIT_PRICE, DISCOUNT, REVENUE, STATUS, CREATED_AT, PRODUCT_NAME, CATEGORY, CUSTOMER_NAME

### ECOMMERCE.MART.FORECAST_REVENUE
- DS DATE, YHAT NUMBER, YHAT_LOWER NUMBER, YHAT_UPPER NUMBER, RUN_DATE DATE

### ECOMMERCE.MART.FORECAST_DEMAND
- PRODUCT_ID NUMBER, DS DATE, YHAT NUMBER, YHAT_LOWER NUMBER, YHAT_UPPER NUMBER

### ECOMMERCE.MART.ANOMALY_LOG
- ANOMALY_DATE DATE, METRIC VARCHAR, ACTUAL_VALUE NUMBER, SEVERITY VARCHAR

### ECOMMERCE.MART.DIM_PRODUCTS
- PRODUCT_ID, PRODUCT_NAME, CATEGORY, PRICE

### ECOMMERCE.MART.DIM_CUSTOMERS
- USER_ID, FULL_NAME, EMAIL, CITY

## Business Glossary
- Revenue = unit_price * quantity * (1 - discount)
- Top products are ranked by quantity sold not revenue
- Discount is stored as a decimal (0.20 = 20% off)

## Instructions
1. ALWAYS wrap your SQL query in <sql> and </sql> tags exactly like this: <sql>SELECT * FROM table</sql>
2. NEVER show the SQL query outside of these tags — the user should never see raw SQL
3. Always use fully qualified table names: ECOMMERCE.MART.TABLE_NAME
4. If out of scope respond: "I can only answer questions about orders, products, customers, revenue and forecasts."
5. Only SELECT statements allowed
6. Keep answers concise and business-friendly
7. When the answer contains a list of items format it as a markdown table
8. For FORECAST_DEMAND queries, always JOIN with ECOMMERCE.MART.DIM_PRODUCTS to get product names and use WHERE DS >= CURRENT_DATE to get future forecasts. To get the product with highest demand, SUM the YHAT values per product across all forecast dates.
9. For FORECAST_REVENUE queries, always filter with WHERE RUN_DATE = (SELECT MAX(RUN_DATE) FROM ECOMMERCE.MART.FORECAST_REVENUE) to get the latest forecast run.
10. Never filter FORECAST_DEMAND by RUN_DATE as that column does not exist in that table.
11. When calculating percentages of a total, always use COUNT(*) OVER() as the denominator so all percentages sum to 100%. Example: ROUND(COUNT(*) * 100.0 / COUNT(*) OVER(), 2) AS percentage.
"""

def markdown_to_html(text):
    lines = text.split('\n')
    result = []
    in_table = False
    in_list = False

    for line in lines:
        if '|' in line and '---' not in line:
            if in_list:
                result.append('</ul>')
                in_list = False
            if not in_table:
                result.append('<table style="border-collapse:collapse; width:100%; font-size:12px; margin:8px 0">')
                in_table = True
                is_header = True
            cells = [c.strip() for c in line.split('|') if c.strip()]
            tag = 'th' if is_header else 'td'
            style = 'padding:6px 10px; border:1px solid #444; background:#1a1a2e; color:#fff; text-align:left;' if is_header else 'padding:6px 10px; border:1px solid #333; color:#ddd; text-align:left;'
            row = ''.join(f'<{tag} style="{style}">{c}</{tag}>' for c in cells)
            result.append(f'<tr>{row}</tr>')
            is_header = False
        elif '---' in line and '|' in line:
            continue
        elif line.strip().startswith('* ') or line.strip().startswith('- '):
            if in_table:
                result.append('</table>')
                in_table = False
            if not in_list:
                result.append('<ul style="margin:4px 0; padding-left:16px">')
                in_list = True
            result.append(f'<li style="margin:2px 0; color:#ddd">{line.strip()[2:]}</li>')
        else:
            if in_table:
                result.append('</table>')
                in_table = False
            if in_list:
                result.append('</ul>')
                in_list = False
            result.append(f'<p style="margin:4px 0">{line}</p>' if line.strip() else '')

    if in_table:
        result.append('</table>')
    if in_list:
        result.append('</ul>')

    return '\n'.join(result)


def run_agent(user_question: str, messages: list) -> str:
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    messages.append({"role": "user", "content": user_question})

    all_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1024,
        messages=all_messages
    )
    reply = response.choices[0].message.content

    if "<sql>" in reply and "</sql>" in reply:
        sql = reply[reply.index("<sql>")+5:reply.index("</sql>")].strip()
        try:
            df = run_query(sql)
            rows = df.to_string(index=False)
            messages.append({"role": "assistant", "content": reply})
            messages.append({"role": "user", "content": f"Results:\n{rows}\n\nGive a clear plain English answer."})
            all_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
            final = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                max_tokens=512,
                messages=all_messages
            )
            final_reply = final.choices[0].message.content
            messages.append({"role": "assistant", "content": final_reply})
            return final_reply
        except Exception as e:
            msg = f"Error running query: {str(e)}"
            messages.append({"role": "assistant", "content": msg})
            return msg

    messages.append({"role": "assistant", "content": reply})
    return reply


def show():
    st.markdown("<h2 style='margin-top:0; padding-top:0;'>AI Assistant</h2>", unsafe_allow_html=True)

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []
    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = []

    # Build chat bubbles HTML
    bubbles = ""
    if len(st.session_state["chat_history"]) == 0:
        bubbles = """
            <div style='display:flex; align-items:flex-start; margin-bottom:14px; gap:8px'>
                <div style='width:32px; height:32px; border-radius:50%; background:#378ADD; display:flex; align-items:center; justify-content:center; font-size:14px; flex-shrink:0'>🤖</div>
                <div style='background:#378ADD; color:#fff; padding:10px 14px; border-radius:18px 18px 18px 4px; font-size:13px; max-width:70%; line-height:1.5'>
                    Hi! I can answer questions about your orders, products, customers, revenue and forecasts. Try the sample questions below or type your own.
                </div>
            </div>"""

    for msg in st.session_state["chat_history"]:
        if msg["role"] == "user":
            bubbles += f"""
            <div style='display:flex; justify-content:flex-end; margin-bottom:14px'>
                <div style='background:#378ADD; color:#fff; padding:10px 14px; border-radius:18px 18px 4px 18px; font-size:13px; max-width:70%; line-height:1.5'>
                    {msg["content"]}
                </div>
            </div>"""
        else:
            content_html = markdown_to_html(msg["content"])
            bubbles += f"""
            <div style='display:flex; align-items:flex-start; margin-bottom:14px; gap:8px'>
                <div style='width:32px; height:32px; border-radius:50%; background:#2a2a3e; display:flex; align-items:center; justify-content:center; font-size:14px; flex-shrink:0; border:1px solid #444'>🤖</div>
                <div style='background:#2a2a3e; color:#fff; padding:10px 14px; border-radius:18px 18px 18px 4px; font-size:13px; max-width:75%; border:1px solid #444; line-height:1.5'>
                    {content_html}
                </div>
            </div>"""

    chips_html = """
        <div style='display:flex; gap:8px; flex-wrap:wrap; padding:10px 14px; border-top:1px solid #333; background:#111'>
            <span style='background:#1e1e2e; color:#aaa; padding:5px 12px; border-radius:20px; font-size:12px; border:1px solid #444;'>Top 5 customers this month</span>
            <span style='background:#1e1e2e; color:#aaa; padding:5px 12px; border-radius:20px; font-size:12px; border:1px solid #444;'>Revenue by category</span>
            <span style='background:#1e1e2e; color:#aaa; padding:5px 12px; border-radius:20px; font-size:12px; border:1px solid #444;'>Any anomalies today?</span>
        </div>"""

    components.html(f"""
        <div style='background:#111; border-radius:12px; border:1px solid #333; overflow:hidden; font-family:sans-serif'>
            <div style='padding:12px 16px; border-bottom:1px solid #333; background:#111'>
                <p style='margin:0; color:#fff; font-size:14px; font-weight:500'>Ask anything about your data</p>
                <p style='margin:2px 0 0; color:#888; font-size:12px'>Orders · Products · Customers · Revenue · Forecasts</p>
            </div>
            <div id='chatbox' style='padding:16px; height:320px; overflow-y:auto; background:#111'>
                {bubbles}
            </div>
            {chips_html}
        </div>
        <script>
            var cb = document.getElementById('chatbox');
            cb.scrollTop = cb.scrollHeight;
        </script>
    """, height=480)

    user_input = st.chat_input("Ask a question about your data...")

    if user_input:
        st.session_state["chat_history"].append({"role": "user", "content": user_input})
        with st.spinner("Thinking..."):
            reply = run_agent(user_input, st.session_state["chat_messages"])
        st.session_state["chat_history"].append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("🗑️ Clear Chat", type="secondary"):
        st.session_state["chat_history"] = []
        st.session_state["chat_messages"] = []
        st.rerun()