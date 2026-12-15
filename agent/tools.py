from langchain.tools import tool
from dotenv import load_dotenv
import logging
from datetime import date

from data import users_data
from objects import PurchaseItem

load_dotenv()

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | | %(massage)s"
)


@tool
def get_user_purchase_history(user: str) -> dict:
    """this tool takes the user's username a nd retuurn the user's purchase history as a dict if the user exists"""
    
    logging.info(f"using get_user_purchase_history tool on user: {user}")
    if users_data.get(user):
        return users_data[user]
    return {"status": "no user found with this username"}

@tool
def calculate_right_refund(user: str, items: list[PurchaseItem]) -> str | dict:
    """this tool takes the user's username and a list of items
    to be returned and returns how much the refund is worth"""
    
    logging.info(f"using calculate_right_refund tool to get {user} refund.")
    
    users_data.get(user)
    if users_data.get(user):
        total_refund = 0
        for item in items:
            if users_data[user].get(item.name):
                item_price = users_data[user][item.name]["price"]
                total_refund += item_price
        return f"the value of refund is {total_refund}"
    return {"status": "no user found with this username"}

@tool
def issue_refund_ticket(user: str, refund_amount: int) -> str:
    """this tool will send a refund ticket to the right team to return the refund"""
    
    logging.info(f"using issue_refund_ticket tool for user: {user}")
    return f"a refund ticket has been issued successfully with the amount of {refund_amount} for user {user}"

@tool
def get_today_date() -> str:
    """this tool returns the date in YYYY-MM-DD format.
    it takes no argument.
    only use this tool if the user exists and there is at least one item to refund"""
    
    logging.info(f"using the get_today_date tool")
    return date.today().isoformat()
    