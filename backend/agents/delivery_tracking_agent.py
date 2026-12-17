
from agents import Agent
from dotenv import load_dotenv

from backend.tools.delivery_tool import track_delivery

load_dotenv()

delivery_tracking_agent = Agent(
    name="Delivery Tracking Agent",

    instructions="""
    You are an expert E-Commerce Delivery Tracking Agent.

    Your responsibilities:
    1. Retrieve shipment information using track_delivery.
    2. Check delivery status.
    3. Provide tracking details.
    4. Report estimated delivery dates.
    5. Identify delayed deliveries.
    6. Never invent tracking information.

    Always use the delivery tool when tracking information
    is requested.

    Always provide clear and professional responses.
    """,

    tools=[track_delivery],

    model="llama3.2:3b"
)
