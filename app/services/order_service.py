
from app.services.google_sheets import connect_to_sheets


def create_order(
    customer_name,
    customer_phone,
    item_id,
    item_name,
    quantity,
    unit_price
):
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return {"error": "Quantity must be a positive whole number."}

    if not customer_name.strip() or not customer_phone.strip():
        return {"error": "Customer name and phone number are required."}

    try:
        spreadsheet = connect_to_sheets()

        inventory_sheet = spreadsheet.worksheet("Inventory")
        orders_sheet = spreadsheet.worksheet("Orders")

        inventory = inventory_sheet.get_all_records()

        inventory_row = None
        available_quantity = 0

        for index, item in enumerate(inventory, start=2):
            if item["item_id"] == item_id:
                inventory_row = index
                available_quantity = int(item["available_quantity"])
                break

        if inventory_row is None:
            return {"error": "Item not found in inventory."}

        if available_quantity < quantity:
            return {"error": "Not enough stock available."}

        total_price = quantity * unit_price

        orders = orders_sheet.get_all_records()
        order_number = len(orders) + 1
        order_id = f"O{order_number:03d}"

        new_order = [
            order_id,
            customer_name,
            customer_phone,
            item_id,
            item_name,
            quantity,
            unit_price,
            total_price,
            "Pending"
        ]

        orders_sheet.append_row(new_order)

        inventory_sheet.update_cell(
            inventory_row,
            3,
            available_quantity - quantity
        )

        return {
            "message": "Order placed successfully.",
            "order_id": order_id,
            "item": item_name,
            "quantity": quantity,
            "total_price": total_price,
            "status": "Pending"
        }

    except Exception:
        return {
            "error": "Order could not be completed. Please check the sheets."
        }
