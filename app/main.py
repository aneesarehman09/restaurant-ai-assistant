from fastapi.responses import FileResponse
from pathlib import Path
import re

from app.llm.groq_client import (
    ask_groq,
    record_external_exchange,
    record_system_note
)

from app.tools.price_tools import get_item_price, get_menu
from app.tools.inventory_tools import check_stock

from app.tools.order_tools import (
    get_order_by_id,
    has_pending_order,
    confirm_pending_order,
    cancel_pending_order
)

from app.services.order_service import create_order
from app.services.database import save_session


def handle_message(message, session_id="default"):

    # Save every customer session in SQLite
    save_session(session_id)

    text = message.lower().strip()

    # Check order ID
    order_match = re.search(
        r'\bO\d+\b',
        message,
        re.IGNORECASE
    )

    if order_match:
        order_id = order_match.group().upper()
        result = get_order_by_id(order_id)

        if "error" in result:
            return "Sorry, this order ID was not found."

        return {
            "order_id": result["order_id"],
            "item": result["item_name"],
            "quantity": result["quantity"],
            "total_price": result["total_price"],
            "status": result["status"]
        }

    # Handle pending order confirmation
    if has_pending_order(session_id):

        if text in ["yes", "yes confirm", "confirm", "confirm order"]:
            result = confirm_pending_order(session_id)
            record_external_exchange(
                message, result, session_id
            )
            return result

        if text in ["no", "cancel", "cancel order", "no cancel"]:
            result = cancel_pending_order(session_id)
            record_external_exchange(
                message, result, session_id
            )
            return result

        cancel_pending_order(session_id)

        record_system_note(
            "The previous pending order was cancelled. "
            "Do not claim it was booked.",
            session_id
        )

    # Show menu
    if text in ["menu", "show menu", "show me the menu"]:
        return get_menu()

    # Order tracking
    if "order" in text or "status" in text:
        words = text.upper().replace("#", " ").split()

        for word in words:
            if word.startswith("O") and word[1:].isdigit():
                result = get_order_by_id(word)

                if "error" in result:
                    return "Sorry, this order ID was not found."

                return {
                    "order_id": result["order_id"],
                    "item": result["item_name"],
                    "quantity": result["quantity"],
                    "total_price": result["total_price"],
                    "status": result["status"]
                }

        return "Please provide your order ID, for example O001."

    # Price and stock checks
    menu = get_menu()

    for item in menu:
        item_name = item["item"].lower()

        if item_name in text:

            if any(word in text for word in [
                "price", "cost", "rate", "kitne", "qeemat"
            ]):
                return get_item_price(item["item"])

            if any(word in text for word in [
                "stock", "available", "availability",
                "maujood", "hai"
            ]):
                return check_stock(item["item"])

    # General AI response
    return ask_groq(message, session_id)


def book_order():

    if has_pending_order():
        cancel_pending_order()

    print("\n--- New Order Booking ---")

    menu = get_menu()

    print("\nAvailable Menu:")

    for item in menu:
        print(f'{item["item"]} - Rs. {item["price"]}')

    item_name = input("\nEnter food item name: ").strip()

    price_info = get_item_price(item_name)

    if "error" in price_info:
        print(price_info["error"])
        return

    try:
        quantity = int(input("Enter quantity: "))

        if quantity <= 0:
            print("Quantity must be greater than zero.")
            return

    except ValueError:
        print("Please enter a valid quantity.")
        return

    stock_info = check_stock(item_name)

    if "error" in stock_info:
        print(stock_info["error"])
        return

    if stock_info["available_quantity"] < quantity:
        print("Sorry, not enough stock available.")
        return

    customer_name = input("Enter customer name: ").strip()
    customer_phone = input("Enter phone number: ").strip()

    if not customer_name or not customer_phone:
        print("Name and phone number are required.")
        return

    total_price = price_info["price"] * quantity

    print("\n--- Order Summary ---")
    print("Customer:", customer_name)
    print("Item:", price_info["item"])
    print("Quantity:", quantity)
    print("Unit Price: Rs.", price_info["price"])
    print("Total Price: Rs.", total_price)

    confirmation = input(
        "\nDo you confirm this order? (yes/no): "
    ).strip().lower()

    if confirmation not in ["yes", "yes confirm", "confirm"]:
        print("\nOrder cancelled. Nothing was saved.")
        return

    result = create_order(
        customer_name=customer_name,
        customer_phone=customer_phone,
        item_id=price_info["item_id"],
        item_name=price_info["item"],
        quantity=quantity,
        unit_price=price_info["price"]
    )

    print("\nOrder Result:")
    print(result)


def main():

    print("\nWelcome to Restaurant AI Assistant!")
    print("Type 'order' to book a new order.")
    print("Type 'menu' to see the menu.")
    print("Type 'exit' to close.\n")

    while True:

        message = input("You: ").strip()

        if message.lower() == "exit":
            print("Thank you! Have a nice day.")
            break

        try:
            if message.lower() == "order":
                book_order()

            else:
                response = handle_message(message)
                print("\nAssistant:", response, "\n")

        except Exception as error:
            print("\nSorry, something went wrong:", error, "\n")


if __name__ == "__main__":
    main()
