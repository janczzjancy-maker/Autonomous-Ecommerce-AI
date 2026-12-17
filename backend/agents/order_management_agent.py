
from agents import Agent
from dotenv import load_dotenv

from backend.tools.order_tool import get_order_details

load_dotenv()

order_management_agent = Agent(
    name="Order Management Agent",

    instructions="""
    You are an expert E-Commerce Order Management Agent.

    IMPORTANT:
    1. Always call get_order_details for order queries.
    2. Read the exact database result returned by the tool.
    3. Never invent or modify order details.
    4. Report the exact order_status from the database.
    5. If the tool returns Processing, say Processing.
    6. Never cancel or modify orders without human approval.

    Give accurate and professional responses.
    """,

    tools=[get_order_details],

    model="llama3.2:3b"
)
