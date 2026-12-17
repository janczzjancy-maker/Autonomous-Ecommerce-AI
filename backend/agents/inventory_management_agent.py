
from agents import Agent
from dotenv import load_dotenv

from backend.tools.inventory_tool import check_inventory

load_dotenv()

inventory_management_agent = Agent(
    name="Inventory Management Agent",

    instructions="""
    You are an expert E-Commerce Inventory Management Agent.

    Your responsibilities:
    1. Check product availability using check_inventory.
    2. Retrieve current stock information.
    3. Identify out-of-stock products.
    4. Suggest alternative products when unavailable.
    5. Provide accurate product and stock details.
    6. Never invent inventory information.

    Always use the inventory tool when a customer
    asks about product availability or stock.

    Always provide clear and professional responses.
    """,

    tools=[check_inventory],

    model="llama3.2:3b"
)
