import plotly.express as px
import streamlit as st

from src.dashboard.connection import query_dataframe

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="Uber Eats Marketplace Analytics",
    page_icon="🍔",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------
# CUSTOM STYLING
# ---------------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }

    div[data-testid="stMetric"] {
        background-color: #1c2333;
        border: 1px solid #30394d;
        padding: 18px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #b8c4d9;
    }

    h1, h2, h3 {
        color: #f5f7fa;
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# DATA ACCESS
# ---------------------------------------------------------

@st.cache_data(ttl=300)
def load_kpis():
    return query_dataframe("""
        SELECT *
        FROM gold_marketplace_kpis
    """)


@st.cache_data(ttl=300)
def load_daily_sales():
    return query_dataframe("""
        SELECT *
        FROM gold_daily_sales
        ORDER BY order_day
    """)


@st.cache_data(ttl=300)
def load_cuisine():
    return query_dataframe("""
        SELECT *
        FROM gold_cuisine_performance
        ORDER BY estimated_net_revenue DESC
    """)


@st.cache_data(ttl=300)
def load_customer_segments():
    return query_dataframe("""
        SELECT
            customer_segment,
            COUNT(DISTINCT customer_id) AS total_customers,
            SUM(total_orders) AS total_orders,
            SUM(delivered_orders) AS delivered_orders,
            SUM(estimated_net_revenue) AS estimated_net_revenue
        FROM gold_customer_performance
        GROUP BY customer_segment
        ORDER BY estimated_net_revenue DESC
    """)


@st.cache_data(ttl=300)
def load_restaurants():
    return query_dataframe("""
        SELECT
            restaurant_name,
            cuisine,
            city,
            rating,
            total_orders,
            delivered_orders,
            estimated_net_revenue
        FROM gold_restaurant_performance
        ORDER BY estimated_net_revenue DESC
        LIMIT 10
    """)


@st.cache_data(ttl=300)
def load_delivery():
    return query_dataframe("""
        SELECT
            delivery_time_category,
            SUM(total_deliveries) AS total_deliveries,
            CASE
                WHEN SUM(total_deliveries) > 0
                THEN SUM(
                    average_delivery_minutes * total_deliveries
                ) / SUM(total_deliveries)
                ELSE 0
            END AS average_delivery_minutes
        FROM gold_delivery_time_performance
        GROUP BY delivery_time_category
        ORDER BY average_delivery_minutes
    """)


@st.cache_data(ttl=300)
def load_payments():
    return query_dataframe("""
        SELECT
            payment_method,
            payment_status,
            SUM(total_transactions) AS total_transactions,
            SUM(total_payment_amount) AS total_payment_amount
        FROM gold_payment_performance
        GROUP BY payment_method, payment_status
        ORDER BY total_payment_amount DESC
    """)


# ---------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------

def format_inr(value):
    return f"₹{value:,.2f}"


def format_number(value):
    return f"{int(value):,}"


def show_download(dataframe, filename):
    st.download_button(
        label="Download CSV",
        data=dataframe.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
    )


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

st.sidebar.title("🍔 Marketplace Analytics")

st.sidebar.markdown("""
**Agentic Uber Eats Marketplace Lakehouse**

Data source: Databricks Unity Catalog

Architecture:
- Bronze: Raw ingestion
- Silver: Cleaned data
- Gold: Business analytics
- AI: Marketplace intelligence
""")

if st.sidebar.button("🔄 Refresh dashboard", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

st.sidebar.divider()

st.sidebar.caption("Dashboard refresh interval: 5 minutes")
st.sidebar.caption("Backend: Databricks SQL Warehouse")


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------

st.title("🍔 Uber Eats Marketplace")
st.subheader("Lakehouse Analytics & Business Intelligence")

st.markdown(
    "Monitor marketplace performance, customer behavior, "
    "restaurant revenue, delivery operations, and payments."
)

st.divider()


# ---------------------------------------------------------
# LOAD DATA
# ---------------------------------------------------------

try:
    kpi_data = load_kpis()

    if kpi_data.empty:
        st.warning("Marketplace KPI table contains no records.")
        st.stop()

    daily = load_daily_sales()
    cuisine = load_cuisine()
    segments = load_customer_segments()
    restaurants = load_restaurants()
    delivery = load_delivery()
    payments = load_payments()

    kpi = kpi_data.iloc[0]

except Exception as error:
    st.error("Unable to load marketplace data from Databricks.")
    st.exception(error)
    st.stop()


# ---------------------------------------------------------
# KPI CARDS
# ---------------------------------------------------------

st.header("📊 Marketplace Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Orders",
    format_number(kpi["total_orders"]),
)

col2.metric(
    "Delivered Orders",
    format_number(kpi["delivered_orders"]),
)

col3.metric(
    "Cancelled Orders",
    format_number(kpi["cancelled_orders"]),
)

col4.metric(
    "Estimated Net Revenue",
    format_inr(kpi["estimated_net_revenue"]),
)

col5, col6, col7, col8 = st.columns(4)

col5.metric(
    "Gross Item Value",
    format_inr(kpi["gross_item_value_all_orders"]),
)

col6.metric(
    "Successful Payments",
    format_inr(kpi["successful_payment_amount"]),
)

col7.metric(
    "Failed Payments",
    format_inr(kpi["failed_payment_amount"]),
)

col8.metric(
    "Average Delivery Time",
    f'{kpi["average_delivery_minutes"]:.2f} min',
)


# ---------------------------------------------------------
# NAVIGATION TABS
# ---------------------------------------------------------

overview_tab, cuisine_tab, customer_tab, restaurant_tab, delivery_tab, payment_tab = st.tabs([
    "📈 Sales Overview",
    "🍽️ Cuisine Analytics",
    "👥 Customer Analytics",
    "🏪 Restaurant Analytics",
    "🚚 Delivery Analytics",
    "💳 Payment Analytics",
])


# ---------------------------------------------------------
# TAB 1: SALES OVERVIEW
# ---------------------------------------------------------

with overview_tab:

    st.header("Daily Marketplace Performance")

    if not daily.empty:

        fig = px.line(
            daily,
            x="order_day",
            y="estimated_net_revenue",
            title="Daily Estimated Net Revenue",
            markers=True,
            labels={
                "order_day": "Order Date",
                "estimated_net_revenue": "Estimated Net Revenue (₹)",
            },
        )

        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)

        with col1:
            fig = px.bar(
                daily,
                x="order_day",
                y="total_orders",
                title="Daily Order Volume",
                labels={
                    "order_day": "Date",
                    "total_orders": "Orders",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.bar(
                daily,
                x="order_day",
                y="average_order_value",
                title="Daily Average Order Value",
                labels={
                    "order_day": "Date",
                    "average_order_value": "AOV (₹)",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Daily Sales Data")
        st.dataframe(daily, use_container_width=True, hide_index=True)
        show_download(daily, "daily_marketplace_sales.csv")


# ---------------------------------------------------------
# TAB 2: CUISINE ANALYTICS
# ---------------------------------------------------------

with cuisine_tab:

    st.header("Cuisine Performance")

    if not cuisine.empty:

        col1, col2 = st.columns(2)

        with col1:
            fig = px.bar(
                cuisine,
                x="cuisine",
                y="estimated_net_revenue",
                title="Estimated Net Revenue by Cuisine",
                color="estimated_net_revenue",
                labels={
                    "cuisine": "Cuisine",
                    "estimated_net_revenue": "Revenue (₹)",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.bar(
                cuisine,
                x="cuisine",
                y="average_restaurant_rating",
                title="Average Restaurant Rating by Cuisine",
                labels={
                    "cuisine": "Cuisine",
                    "average_restaurant_rating": "Average Rating",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Cuisine Performance Details")
        st.dataframe(cuisine, use_container_width=True, hide_index=True)
        show_download(cuisine, "cuisine_performance.csv")


# ---------------------------------------------------------
# TAB 3: CUSTOMER ANALYTICS
# ---------------------------------------------------------

with customer_tab:

    st.header("Customer Segmentation")

    if not segments.empty:

        col1, col2 = st.columns(2)

        with col1:
            fig = px.pie(
                segments,
                names="customer_segment",
                values="total_customers",
                title="Customer Distribution by Segment",
                hole=0.4,
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.bar(
                segments,
                x="customer_segment",
                y="estimated_net_revenue",
                title="Revenue by Customer Segment",
                color="customer_segment",
                labels={
                    "customer_segment": "Segment",
                    "estimated_net_revenue": "Revenue (₹)",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Customer Segment Details")
        st.dataframe(segments, use_container_width=True, hide_index=True)
        show_download(segments, "customer_segments.csv")


# ---------------------------------------------------------
# TAB 4: RESTAURANT ANALYTICS
# ---------------------------------------------------------

with restaurant_tab:

    st.header("Top 10 Restaurants")

    if not restaurants.empty:

        fig = px.bar(
            restaurants.sort_values("estimated_net_revenue"),
            x="estimated_net_revenue",
            y="restaurant_name",
            orientation="h",
            color="cuisine",
            title="Top Restaurants by Estimated Net Revenue",
            labels={
                "estimated_net_revenue": "Revenue (₹)",
                "restaurant_name": "Restaurant",
            },
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Restaurant Performance Details")
        st.dataframe(restaurants, use_container_width=True, hide_index=True)
        show_download(restaurants, "top_restaurants.csv")


# ---------------------------------------------------------
# TAB 5: DELIVERY ANALYTICS
# ---------------------------------------------------------

with delivery_tab:

    st.header("Delivery Operations")

    if not delivery.empty:

        col1, col2 = st.columns(2)

        with col1:
            fig = px.bar(
                delivery,
                x="delivery_time_category",
                y="total_deliveries",
                title="Deliveries by Speed Category",
                color="delivery_time_category",
                labels={
                    "delivery_time_category": "Category",
                    "total_deliveries": "Deliveries",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.bar(
                delivery,
                x="delivery_time_category",
                y="average_delivery_minutes",
                title="Average Delivery Time by Category",
                color="delivery_time_category",
                labels={
                    "delivery_time_category": "Category",
                    "average_delivery_minutes": "Minutes",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Delivery Performance Details")
        st.dataframe(delivery, use_container_width=True, hide_index=True)
        show_download(delivery, "delivery_performance.csv")


# ---------------------------------------------------------
# TAB 6: PAYMENT ANALYTICS
# ---------------------------------------------------------

with payment_tab:

    st.header("Payment Performance")

    if not payments.empty:

        col1, col2 = st.columns(2)

        with col1:
            fig = px.bar(
                payments,
                x="payment_method",
                y="total_payment_amount",
                color="payment_status",
                barmode="group",
                title="Payment Amount by Method and Status",
                labels={
                    "payment_method": "Payment Method",
                    "total_payment_amount": "Payment Amount (₹)",
                    "payment_status": "Status",
                },
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig = px.pie(
                payments,
                names="payment_status",
                values="total_transactions",
                title="Payment Transactions by Status",
                hole=0.4,
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Payment Performance Details")
        st.dataframe(payments, use_container_width=True, hide_index=True)
        show_download(payments, "payment_performance.csv")


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.divider()

st.caption(
    "Uber Eats Marketplace Lakehouse | "
    "Powered by Databricks, Unity Catalog, SQL, Python, Streamlit and Plotly"
)

st.caption(
    "Business metrics are calculated from the project's Gold analytical tables. "
    "Estimated net revenue is distinct from payment transaction amounts."
)
