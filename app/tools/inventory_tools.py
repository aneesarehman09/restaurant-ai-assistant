
from app.services.google_sheets import get_sheet_data


def check_stock(item_name):
    """Check available quantity of a food item."""

    inventory = get_sheet_data("Inventory")

    for item in inventory:
        if item["item_name"].strip().lower() == item_name.strip().lower():
            quantity = int(item["available_quantity"])

            return {
                "item": item["item_name"],
                "available_quantity": quantity,
                "available": quantity > 0
            }

    return {"error": "Item not found in inventory."}


if __name__ == "__main__":
    print(check_stock("Zinger Burger"))
    print(check_stock("Chicken Pizza"))
