
from app.services.google_sheets import get_sheet_data


def get_item_price(item_name):
    prices = get_sheet_data("Prices")

    for item in prices:
        if item["item_name"].strip().lower() == item_name.strip().lower():
            return {
                "item_id": item["item_id"],
                "item": item["item_name"],
                "price": int(item["price"]),
                "category": item["category"]
            }

    return {"error": "Sorry, this item was not found in our menu."}


def get_menu():
    prices = get_sheet_data("Prices")

    menu = []

    for item in prices:
        menu.append({
            "item_id": item["item_id"],
            "item": item["item_name"],
            "price": int(item["price"]),
            "category": item["category"]
        })

    return menu


if __name__ == "__main__":
    print("Checking Zinger Burger price:")
    print(get_item_price("Zinger Burger"))

    print("\nComplete Menu:")
    print(get_menu())
