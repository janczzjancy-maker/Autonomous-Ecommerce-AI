
import uuid
import re

from agents import Agent, Runner
from dotenv import load_dotenv
from backend.database.db import SessionLocal
from backend.database.models import Order, Payment, Delivery

from backend.agents.customer_support_agent import customer_support_agent
from backend.agents.order_management_agent import order_management_agent
from backend.agents.inventory_management_agent import inventory_management_agent
from backend.agents.payment_verification_agent import payment_verification_agent
from backend.agents.delivery_tracking_agent import delivery_tracking_agent


from backend.services.conversation_service import save_message, get_conversation_history
from backend.services.agent_log_service import save_agent_log

from backend.tools.approval_tool import create_approval_request

load_dotenv()


# ---------------- MANAGER AGENT ----------------

manager_agent = Agent(
    name="E-Commerce Manager Agent",
    instructions="""
    You are the central E-Commerce Manager Agent.

    Coordinate the five specialist agents.

    Never invent order, payment, inventory or delivery details.

    Refunds and cancellations always require human approval.

    Never execute cancellations or refunds without approval.

    Provide professional and helpful customer responses.
    """,
    handoffs=[
        customer_support_agent,
        order_management_agent,
        inventory_management_agent,
        payment_verification_agent,
        delivery_tracking_agent
    ],
    model="llama3.2:3b"
)


# ---------------- MANAGER REQUEST ----------------

async def run_manager_request(
    customer_request: str,
    session_id: str = None,
    order_id: int = None
):

    if not session_id:
        session_id = str(uuid.uuid4())

    request = customer_request.lower()

    # Extract Order ID
    if not order_id:
        match = re.search(r"\border\s*#?\s*(\d+)\b", request)

        if match:
            order_id = int(match.group(1))

    # Save customer message
    save_message(
        session_id=session_id,
        role="customer",
        message=customer_request,
        order_id=order_id
    )

    # ---------------- CANCELLATION APPROVAL ----------------

    if re.search(r"\b(cancel|cancellation)\b", request):

        if not order_id:
            return "Please provide the order ID for the cancellation request."

        approval_result = create_approval_request(
            order_id=order_id,
            action="cancellation",
            reason=customer_request
        )

        if "error" in approval_result:
            return approval_result["error"]

        final_response = (
            f"Cancellation request created successfully. "
            f"Approval ID: {approval_result['approval_id']}. "
            f"Order ID: {order_id}. "
            f"Status: Pending. "
            "The order has NOT been cancelled. "
            "Human approval is required before cancellation."
        )

        save_message(
            session_id=session_id,
            role="assistant",
            message=final_response,
            order_id=order_id
        )

        save_agent_log(
            session_id=session_id,
            agent_name="E-Commerce Manager Agent",
            action="Human Cancellation Approval Request",
            input_text=customer_request,
            output_text=final_response,
            status="Success"
        )

        return final_response


    # ---------------- COMPLETE ORDER SUMMARY ----------------

    if order_id and all(word in request for word in ["payment", "delivery"]) and any(word in request for word in ["summarize", "summary", "analyze"]):
        db = SessionLocal()
        try:
            order = db.query(Order).filter_by(id=order_id).first()
            payment = db.query(Payment).filter_by(order_id=order_id).first()
            delivery = db.query(Delivery).filter_by(order_id=order_id).first()

            if not order:
                final_response = f"Order {order_id} was not found."
            else:
                final_response = (
                    f"Order ID: {order_id}\\n"
                    f"Order Status: {order.status}\\n"
                    f"Payment Status: {payment.status if payment else 'No payment record'}\\n"
                    f"Delivery Status: {delivery.status if delivery else 'No delivery record'}"
                )

            save_message(session_id=session_id, role="assistant", message=final_response, order_id=order_id)
            save_agent_log(session_id=session_id, agent_name="E-Commerce Manager Agent", action="Complete Order Summary", input_text=customer_request, output_text=final_response, status="Success")
            return final_response
        finally:
            db.close()

    # ---------------- AGENT ROUTING ----------------

    # Customer complaints must be checked FIRST
    if any(word in request for word in [
        "damaged",
        "broken",
        "defective",
        "complaint",
        "replacement",
        "return",
        "customer support",
        "received a",
        "wrong item",
        "not working",
        "poor quality"
    ]):

        selected_agent = customer_support_agent

    # Payment requests
    elif any(word in request for word in [
        "payment",
        "paid",
        "failed",
        "transaction",
        "refund"
    ]):

        selected_agent = payment_verification_agent

    # Inventory requests
    elif any(word in request for word in [
        "stock",
        "inventory",
        "available",
        "out of stock"
    ]):

        selected_agent = inventory_management_agent

    # Delivery requests
    elif any(word in request for word in [
        "delivery",
        "tracking",
        "shipment",
        "track",
        "package"
    ]):

        selected_agent = delivery_tracking_agent

    # Order requests
    elif any(word in request for word in [
        "order",
        "status"
    ]):

        selected_agent = order_management_agent

    # General customer queries
    else:

        selected_agent = customer_support_agent

    print(f"\nManager selected: {selected_agent.name}")

    # ---------------- RUN SELECTED AGENT ----------------

    try:

        result = await Runner.run(
            selected_agent,
            customer_request
        )

        final_response = result.final_output

        # Save assistant response
        save_message(
            session_id=session_id,
            role="assistant",
            message=final_response,
            order_id=order_id
        )

        # Save agent execution log
        save_agent_log(
            session_id=session_id,
            agent_name=selected_agent.name,
            action="Customer Request Processing",
            input_text=customer_request,
            output_text=final_response,
            status="Success"
        )

        return final_response

    except Exception as error:

        save_agent_log(
            session_id=session_id,
            agent_name=selected_agent.name,
            action="Customer Request Processing",
            input_text=customer_request,
            output_text=str(error),
            status="Failed"
        )

        raise
