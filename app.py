
import streamlit as st
import pandas as pd
import asyncio
import uuid

from openai import AsyncOpenAI
from agents import (
    set_default_openai_client,
    set_default_openai_api,
    set_tracing_disabled
)

from backend.database.db import SessionLocal
from backend.database.models import (
    Order,
    Customer,
    Product,
    Payment,
    Delivery,
    ApprovalRequest,
    ConversationMessage,
    AgentExecutionLog
)
from backend.tools.approval_review_tool import review_approval
from backend.agents.agent_team import run_manager_request


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Autonomous E-Commerce AI",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- OLLAMA CONFIG ----------------

ollama_client = AsyncOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

set_tracing_disabled(True)

set_default_openai_client(
    ollama_client,
    use_for_tracing=False
)

set_default_openai_api("chat_completions")


# ---------------- PAGE DESIGN ----------------

st.markdown("""
<style>

/* Main background */

.stApp {
    background-color: #0b1120;
    color: #f8fafc;
}

/* Header */

[data-testid="stHeader"] {
    background-color: #0b1120;
}

/* Sidebar */

[data-testid="stSidebar"] {
    background-color: #111827;
}

[data-testid="stSidebar"] * {
    color: #f8fafc !important;
}

/* Headings */

h1, h2, h3, h4 {
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* General text */

p, label, .stMarkdown, .stCaption {
    color: #e2e8f0 !important;
}

/* Metrics */

[data-testid="stMetric"] {
    background-color: #1e293b !important;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #475569;
}

[data-testid="stMetricLabel"] {
    color: #cbd5e1 !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: bold;
}

/* Text inputs */

.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    background-color: #1e293b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    border: 1px solid #64748b !important;
}

/* AI CHAT INPUT - IMPORTANT FIX */

[data-testid="stChatInput"] {
    background-color: #111827 !important;
    border: 1px solid #64748b !important;
    border-radius: 12px !important;
}

[data-testid="stChatInput"] textarea {
    background-color: #111827 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    font-size: 16px !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #cbd5e1 !important;
    -webkit-text-fill-color: #cbd5e1 !important;
    opacity: 1 !important;
}

/* Chat messages */

[data-testid="stChatMessage"] {
    background-color: #172033 !important;
    border: 1px solid #334155;
    border-radius: 12px;
}

[data-testid="stChatMessage"] p {
    color: #ffffff !important;
}

/* Buttons */

.stButton button {
    background-color: #2563eb !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 8px;
    font-weight: 600;
}

.stButton button:hover {
    background-color: #1d4ed8 !important;
}

/* Tables */

[data-testid="stDataFrame"] {
    border: 1px solid #475569;
    border-radius: 10px;
}

/* Alerts */

[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Dividers */

hr {
    border-color: #334155 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

def load_dashboard_data():

    db = SessionLocal()

    try:
        orders = db.query(Order).all()
        customers = db.query(Customer).all()
        products = db.query(Product).all()
        payments = db.query(Payment).all()
        deliveries = db.query(Delivery).all()
        approvals = db.query(ApprovalRequest).all()

        conversations = (
            db.query(ConversationMessage)
            .order_by(ConversationMessage.timestamp.desc())
            .limit(100)
            .all()
        )

        logs = (
            db.query(AgentExecutionLog)
            .order_by(AgentExecutionLog.timestamp.desc())
            .limit(100)
            .all()
        )

        order_data = []

        for order in orders:

            customer = db.query(Customer).filter(
                Customer.id == order.customer_id
            ).first()

            product = db.query(Product).filter(
                Product.id == order.product_id
            ).first()

            order_data.append({
                "Order ID": order.id,
                "Customer": customer.name if customer else "Unknown",
                "Product": product.name if product else "Unknown",
                "Quantity": order.quantity,
                "Status": order.status
            })

        approval_data = [
            {
                "ID": item.id,
                "Order ID": item.order_id,
                "Action": item.action,
                "Reason": item.reason,
                "Status": item.status
            }
            for item in approvals
        ]

        conversation_data = [
            {
                "Session": item.session_id,
                "Order ID": item.order_id,
                "Role": item.role,
                "Message": item.message,
                "Time": item.timestamp
            }
            for item in conversations
        ]

        log_data = [
            {
                "Session": item.session_id,
                "Agent": item.agent_name,
                "Action": item.action,
                "Status": item.status,
                "Input": item.input_text,
                "Output": item.output_text,
                "Time": item.timestamp
            }
            for item in logs
        ]

        return {
            "orders": orders,
            "customers": customers,
            "products": products,
            "payments": payments,
            "deliveries": deliveries,
            "approvals": approvals,
            "order_data": order_data,
            "approval_data": approval_data,
            "conversation_data": conversation_data,
            "log_data": log_data
        }

    finally:
        db.close()


data = load_dashboard_data()


# ---------------- SESSION STATE ----------------

if "chat_session_id" not in st.session_state:
    st.session_state.chat_session_id = str(uuid.uuid4())

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []


# ---------------- SIDEBAR ----------------

st.sidebar.title("🛒 E-COMMERCE AI")
st.sidebar.caption("Autonomous Management Platform")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Orders",
        "AI Assistant",
        "AI Agents",
        "Approvals",
        "Conversations",
        "Analytics",
        "Agent Logs"
    ]
)

st.sidebar.divider()
st.sidebar.success("Database Connected")
st.sidebar.caption("AI Engine: Ollama")
st.sidebar.caption("Model: llama3.2:3b")

st.sidebar.divider()
st.sidebar.caption("Autonomous E-Commerce AI")
st.sidebar.caption("Multi-Agent Architecture | 2026")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("🛒 Autonomous E-Commerce AI")
    st.caption("Collaborative Multi-Agent Order Management System")

    st.divider()

    total_orders = len(data["orders"])

    completed = sum(
        1 for o in data["orders"]
        if o.status.lower() == "completed"
    )

    pending = sum(
        1 for o in data["orders"]
        if o.status.lower() in ["pending", "processing"]
    )

    needs_action = sum(
        1 for a in data["approvals"]
        if a.status == "Pending"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Orders", total_orders)
    c2.metric("Completed Orders", completed)
    c3.metric("Pending Orders", pending)
    c4.metric("Requires Action", needs_action)

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("📦 Order Status")

        if data["orders"]:

            status_counts = pd.Series(
                [o.status for o in data["orders"]]
            ).value_counts()

            st.bar_chart(status_counts)

        else:
            st.info("No orders available.")

    with right:

        st.subheader("💳 Payment Overview")

        if data["payments"]:

            payment_counts = pd.Series(
                [p.status for p in data["payments"]]
            ).value_counts()

            st.bar_chart(payment_counts)

        else:
            st.info("No payment records available.")

    st.divider()

    st.subheader("📋 Recent Orders")

    if data["order_data"]:

        st.dataframe(
            pd.DataFrame(data["order_data"]),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No orders found.")

    st.subheader("🤖 AI Agent Status")

    agents = [
        "Customer Support Agent",
        "Order Management Agent",
        "Inventory Management Agent",
        "Payment Verification Agent",
        "Delivery Tracking Agent",
        "Manager Agent"
    ]

    agent_columns = st.columns(3)

    for index, agent in enumerate(agents):

        with agent_columns[index % 3]:
            st.info(f"🤖 {agent}\n\nConfigured")


# ---------------- ORDERS ----------------

elif page == "Orders":

    st.title("📦 Order Management")
    st.caption("Live orders from SQLite database")

    if data["order_data"]:

        st.dataframe(
            pd.DataFrame(data["order_data"]),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No orders available.")

    st.subheader("Order Details")

    order_id = st.number_input(
        "Enter Order ID",
        min_value=1,
        step=1
    )

    if st.button("Check Order"):

        matching = [
            item for item in data["order_data"]
            if item["Order ID"] == order_id
        ]

        if matching:
            st.json(matching[0])

        else:
            st.error("Order not found.")


# ---------------- AI ASSISTANT ----------------

elif page == "AI Assistant":

    st.title("🤖 AI Customer Assistant")

    st.caption(
        "Ask questions about orders, payments, products and delivery."
    )

    st.info(
        "AI Assistant uses the local Ollama model and "
        "the Python multi-agent backend."
    )

    for message in st.session_state.chat_messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    customer_request = st.chat_input(
        "Type your question here..."
    )

    if customer_request:

        st.session_state.chat_messages.append({
            "role": "user",
            "content": customer_request
        })

        with st.chat_message("user"):
            st.markdown(customer_request)

        with st.chat_message("assistant"):

            with st.spinner("AI Manager is coordinating agents..."):

                try:

                    response = asyncio.run(
                        run_manager_request(
                            customer_request=customer_request,
                            session_id=st.session_state.chat_session_id
                        )
                    )

                    st.markdown(response)

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "content": str(response)
                    })

                except Exception as error:

                    error_message = (
                        "AI Assistant could not process the request. "
                        "Please check whether Ollama is running and "
                        "the llama3.2:3b model is available.\n\n"
                        f"Error: {error}"
                    )

                    st.error(error_message)

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "content": error_message
                    })


# ---------------- AI AGENTS ----------------

elif page == "AI Agents":

    st.title("🤖 AI Agent Control Center")

    agent_names = [
        "Customer Support Agent",
        "Order Management Agent",
        "Inventory Management Agent",
        "Payment Verification Agent",
        "Delivery Tracking Agent",
        "Manager Agent"
    ]

    for name in agent_names:
        st.success(f"● {name} — Configured")

    st.info(
        "Agent execution is handled by the Python multi-agent backend."
    )


# ---------------- APPROVALS ----------------

elif page == "Approvals":

    st.title("🔐 Human Approval Center")
    st.caption("Review sensitive customer actions")

    pending_approvals = [
        item for item in data["approvals"]
        if item.status == "Pending"
    ]

    if pending_approvals:

        for approval in pending_approvals:

            with st.container(border=True):

                st.subheader(f"Approval #{approval.id}")

                st.write("Order ID:", approval.order_id)
                st.write("Action:", approval.action)
                st.write("Reason:", approval.reason)

                col1, col2 = st.columns(2)

                with col1:

                    if st.button(
                        "✅ Approve",
                        key=f"approve_{approval.id}"
                    ):

                        result = review_approval(
                            approval.id,
                            "approve"
                        )

                        if "error" in result:
                            st.error(result["error"])
                        else:
                            st.success(result["message"])

                        st.rerun()

                with col2:

                    if st.button(
                        "❌ Reject",
                        key=f"reject_{approval.id}"
                    ):

                        result = review_approval(
                            approval.id,
                            "reject"
                        )

                        if "error" in result:
                            st.error(result["error"])
                        else:
                            st.warning(result["message"])

                        st.rerun()

    else:
        st.success("No pending approvals.")

    st.subheader("Approval History")

    if data["approval_data"]:

        st.dataframe(
            pd.DataFrame(data["approval_data"]),
            use_container_width=True,
            hide_index=True
        )


# ---------------- CONVERSATIONS ----------------

elif page == "Conversations":

    st.title("💬 Conversation History")

    if data["conversation_data"]:

        st.dataframe(
            pd.DataFrame(data["conversation_data"]),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No conversation history available.")


# ---------------- ANALYTICS ----------------

elif page == "Analytics":

    st.title("📊 Business Analytics")

    st.subheader("Product Inventory")

    inventory_data = [
        {
            "Product": p.name,
            "Price (INR)": p.price,
            "Available Stock": p.stock
        }
        for p in data["products"]
    ]

    if inventory_data:

        inventory_df = pd.DataFrame(inventory_data)

        st.dataframe(
            inventory_df,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            inventory_df.set_index("Product")["Available Stock"]
        )

    st.subheader("🚚 Delivery Status")

    delivery_data = [
        {
            "Order ID": d.order_id,
            "Tracking Number": d.tracking_number,
            "Status": d.status,
            "Estimated Delivery": d.estimated_delivery
        }
        for d in data["deliveries"]
    ]

    if delivery_data:

        st.dataframe(
            pd.DataFrame(delivery_data),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No delivery records available.")


# ---------------- AGENT LOGS ----------------

elif page == "Agent Logs":

    st.title("📜 Agent Execution Logs")

    if data["log_data"]:

        st.dataframe(
            pd.DataFrame(data["log_data"]),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No agent execution logs available.")
