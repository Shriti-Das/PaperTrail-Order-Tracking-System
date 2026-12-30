
import os
import streamlit as st
import requests
import pandas as pd

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="PaperTrail | Operations Dashboard",
    page_icon="📦",
    layout="wide"
)

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

# ---------------------------------
# PAGE TITLE
# ---------------------------------

st.title("📦 PaperTrail")
st.subheader("Order Tracking & Operations Dashboard")

st.caption("Operations overview | Application date: 11 January 2027")

st.divider()

# ---------------------------------
# FETCH DASHBOARD DATA
# ---------------------------------

try:
    response = requests.get(
        f"{API_URL}/dashboard",
        timeout=10
    )

    response.raise_for_status()
    dashboard = response.json()

except requests.exceptions.RequestException:
    st.error(
        "Cannot connect to the backend. "
        "Please start your FastAPI server first."
    )
    st.stop()

# ---------------------------------
# SUMMARY CARDS
# ---------------------------------

st.subheader("Operations Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Orders",
        dashboard["total_orders"]
    )

with col2:
    st.metric(
        "Late Orders",
        dashboard["late_count"],
        delta_color="inverse"
    )

with col3:
    st.metric(
        "At-Risk Orders",
        dashboard["at_risk_count"],
        delta_color="inverse"
    )

st.divider()

# ---------------------------------
# ORDER STAGE DISTRIBUTION
# ---------------------------------

st.subheader("Order Stage Distribution")

stage_counts = dashboard["stage_counts"]

stage_data = pd.DataFrame(
    list(stage_counts.items()),
    columns=["Stage", "Number of Orders"]
)

col1, col2 = st.columns(2)

with col1:
    st.bar_chart(
        stage_data.set_index("Stage")
    )

with col2:
    st.dataframe(
        stage_data,
        use_container_width=True,
        hide_index=True
    )

st.divider()

# ---------------------------------
# LATE AND AT-RISK ORDERS
# ---------------------------------

st.subheader("Orders Requiring Attention")

late_tab, risk_tab = st.tabs(
    ["🔴 Late Orders", "🟠 At-Risk Orders"]
)

with late_tab:
    late_orders = dashboard["late_orders"]

    if late_orders:
        st.dataframe(
            late_orders,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("No late orders!")

with risk_tab:
    risk_orders = dashboard["at_risk_orders"]

    if risk_orders:
        st.dataframe(
            risk_orders,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("No at-risk orders!")

st.divider()

# ---------------------------------
# ORDER SEARCH AND FILTERING
# ---------------------------------

st.subheader("🔎 Search and Filter Orders")

col1, col2, col3 = st.columns(3)

with col1:
    selected_stage = st.selectbox(
        "Filter by Stage",
        [
            "ALL",
            "RECEIVED",
            "DOCS_CHECKED",
            "SUBMITTED",
            "ISSUED",
            "DELIVERED",
            "ON_HOLD"
        ]
    )

with col2:
    late_filter = st.selectbox(
        "Late Status",
        ["ALL", "LATE", "NOT LATE"]
    )

with col3:
    risk_filter = st.selectbox(
        "At-Risk Status",
        ["ALL", "AT RISK", "NOT AT RISK"]
    )

# Build filter parameters
params = {}

if selected_stage != "ALL":
    params["stage"] = selected_stage

if late_filter != "ALL":
    params["late"] = late_filter == "LATE"

if risk_filter != "ALL":
    params["at_risk"] = risk_filter == "AT RISK"

# Fetch filtered orders
try:
    filter_response = requests.get(
        f"{API_URL}/orders/filter",
        params=params,
        timeout=10
    )

    filter_response.raise_for_status()
    filtered_orders = filter_response.json()

    st.write(f"Matching Orders: {len(filtered_orders)}")

    if filtered_orders:
        st.dataframe(
            filtered_orders,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No orders match the selected filters.")

except requests.exceptions.RequestException as error:
    st.error(f"Unable to fetch filtered orders: {error}")

st.divider()

# ---------------------------------
# PRIORITY RECOMMENDATIONS
# ---------------------------------

st.subheader("⭐ Top 10 Priority Recommendations")

st.caption(
    "Orders ranked by urgency, deadlines and time spent in the current stage."
)

try:
    priority_response = requests.get(
        f"{API_URL}/priority-orders",
        timeout=10
    )

    priority_response.raise_for_status()
    priority_orders = priority_response.json()

    if priority_orders:

        for index, order in enumerate(priority_orders, start=1):

            with st.expander(
                f"{index}. {order['reference']} | "
                f"{order['customer_name']} | "
                f"{order['priority_level']} "
                f"({order['priority_score']} points)"
            ):

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.write("**Service**")
                    st.write(order["service"])

                with col2:
                    st.write("**Current Stage**")
                    st.write(order["stage"])

                with col3:
                    st.write("**Due Date**")
                    st.write(
                        str(order["due_date"])
                        if order["due_date"]
                        else "Not specified"
                    )

                st.write(
                    f"**Days in Current Stage:** "
                    f"{order['days_in_stage']}"
                )

                st.write("**Why is this order prioritized?**")

                for reason in order["reasons"]:
                    st.write(f"- {reason}")

    else:
        st.info("No active priority orders found.")

except requests.exceptions.RequestException as error:
    st.error(f"Unable to load priority orders: {error}")


st.divider()

# ---------------------------------
# ORDER MANAGEMENT
# ---------------------------------

st.subheader("⚙️ Manage Orders")

# Fetch all orders
try:
    all_orders_response = requests.get(
        f"{API_URL}/orders",
        timeout=10
    )

    all_orders_response.raise_for_status()
    all_orders = all_orders_response.json()

    order_references = [
        order["reference"] for order in all_orders
    ]

    selected_reference = st.selectbox(
        "Select an Order",
        order_references,
        key="manage_order"
    )

    # Find selected order
    selected_order = next(
        order for order in all_orders
        if order["reference"] == selected_reference
    )

    st.write("### Selected Order Details")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.write("**Customer**")
        st.write(selected_order["customer_name"])

    with col2:
        st.write("**Current Stage**")
        st.write(selected_order["stage"])

    with col3:
        st.write("**Service**")
        st.write(selected_order["service"])

    st.divider()

    staff_name = st.text_input(
        "Staff Name",
        placeholder="Enter your name",
        key="staff_name"
    )

    # ---------------------------------
    # MOVE TO NEXT STAGE
    # ---------------------------------

    st.write("#### Move to Next Stage")

    if st.button("Move to Next Stage"):
        if not staff_name.strip():
            st.warning("Please enter the staff name.")

        else:
            try:
                result = requests.post(
                    f"{API_URL}/orders/{selected_reference}/next",
                    json={"staff_name": staff_name},
                    timeout=10
                )

                if result.status_code == 200:
                    st.success("Order stage updated successfully!")
                    st.rerun()
                else:
                    st.error(result.json().get("detail", "Update failed"))

            except requests.exceptions.RequestException as error:
                st.error(f"Backend error: {error}")

    st.divider()

    # ---------------------------------
    # PUT ORDER ON HOLD
    # ---------------------------------

    st.write("#### Put Order on Hold")

    hold_reason = st.text_area(
        "Reason for Hold",
        placeholder="Explain why this order needs to be put on hold..."
    )

    if st.button("Put on Hold"):
        if not staff_name.strip():
            st.warning("Please enter the staff name.")

        elif not hold_reason.strip():
            st.warning("A hold reason is mandatory.")

        else:
            try:
                result = requests.post(
                    f"{API_URL}/orders/{selected_reference}/hold",
                    json={
                        "reason": hold_reason,
                        "staff_name": staff_name
                    },
                    timeout=10
                )

                if result.status_code == 200:
                    st.success("Order put on hold successfully!")
                    st.rerun()
                else:
                    st.error(result.json().get("detail", "Hold failed"))

            except requests.exceptions.RequestException as error:
                st.error(f"Backend error: {error}")

    st.divider()

    # ---------------------------------
    # RESUME ORDER
    # ---------------------------------

    st.write("#### Resume Order")

    if selected_order["stage"] == "ON_HOLD":

        if st.button("Resume Order"):
            if not staff_name.strip():
                st.warning("Please enter the staff name.")

            else:
                try:
                    result = requests.post(
                        f"{API_URL}/orders/{selected_reference}/resume",
                        json={"staff_name": staff_name},
                        timeout=10
                    )

                    if result.status_code == 200:
                        st.success("Order resumed successfully!")
                        st.rerun()
                    else:
                        st.error(result.json().get("detail", "Resume failed"))

                except requests.exceptions.RequestException as error:
                    st.error(f"Backend error: {error}")

    else:
        st.info("This order is not currently on hold.")

except requests.exceptions.RequestException as error:
    st.error(f"Unable to load orders: {error}")


st.divider()

# ---------------------------------
# CUSTOMER ORDER TRACKING
# ---------------------------------

st.subheader("🔍 Customer Order Tracking")

st.write(
    "Enter your order reference and registered email "
    "address to check your order status."
)

with st.form("customer_tracking_form"):

    customer_reference = st.text_input(
        "Order Reference",
        placeholder="Example: PT-1001"
    )

    customer_email = st.text_input(
        "Registered Email Address",
        placeholder="Example: customer@example.com"
    )

    track_button = st.form_submit_button("Track My Order")

if track_button:

    if not customer_reference.strip() or not customer_email.strip():
        st.warning("Please enter both your order reference and email.")

    else:
        try:
            tracking_response = requests.post(
                f"{API_URL}/track",
                json={
                    "reference": customer_reference.strip().upper(),
                    "email": customer_email.strip().lower()
                },
                timeout=10
            )

            if tracking_response.status_code == 200:

                order = tracking_response.json()

                st.success("Order found successfully!")

                st.write("### Your Order Details")

                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Order Reference**")
                    st.write(order["reference"])

                    st.write("**Customer Name**")
                    st.write(order["customer_name"])

                    st.write("**Service**")
                    st.write(order["service"])

                with col2:
                    st.write("**Current Stage**")
                    st.info(order["stage"])

                    st.write("**Received Date**")
                    st.write(order["received_on"])

                    st.write("**Last Stage Update**")
                    st.write(order["stage_since"])

                if order["stage"] == "ON_HOLD":
                    st.warning(
                        "Your order is currently on hold. "
                        "Please contact the operations team "
                        "for further information."
                    )

                elif order["stage"] == "DELIVERED":
                    st.success("Your order has been delivered!")

                else:
                    st.info(
                        "Your order is being processed. "
                        "Please check again later for updates."
                    )

            elif tracking_response.status_code == 404:
                st.error(
                    "No matching order found. "
                    "Please verify your reference and email address."
                )

            else:
                st.error(
                    f"Unable to track order: "
                    f"{tracking_response.text}"
                )

        except requests.exceptions.RequestException as error:
            st.error(f"Backend connection error: {error}")


st.divider()

# ---------------------------------
# ORDER HISTORY AND AUDIT TRAIL
# ---------------------------------

st.subheader("📜 Order History & Audit Trail")

st.write(
    "View all recorded activities and changes "
    "made to an individual order."
)

try:
    history_orders_response = requests.get(
        f"{API_URL}/orders",
        timeout=10
    )

    history_orders_response.raise_for_status()

    history_orders = history_orders_response.json()

    history_references = [
        order["reference"] for order in history_orders
    ]

    selected_history_reference = st.selectbox(
        "Select Order to View History",
        history_references,
        key="history_order"
    )

    if st.button("View Order History"):

        history_response = requests.get(
            f"{API_URL}/orders/{selected_history_reference}/history",
            timeout=10
        )

        history_response.raise_for_status()

        history_data = history_response.json()

        if history_data:

            st.success(
                f"Found {len(history_data)} history records."
            )

            history_table = []

            for entry in history_data:
                history_table.append({
                    "Action": entry["action"],
                    "Previous Value": entry["old_value"] or "-",
                    "New Value": entry["new_value"] or "-",
                    "Staff Name": entry["staff_name"],
                    "Timestamp": entry["timestamp"]
                })

            st.dataframe(
                history_table,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No history records available for this order.")

except requests.exceptions.RequestException as error:
    st.error(f"Unable to retrieve order history: {error}")
