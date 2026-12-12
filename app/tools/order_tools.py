
from app.services.google_sheets import get_sheet_data

from app.services.database import (
    initialize_database,
    save_session,
    save_pending_order,
    get_pending_order,
    delete_pending_order
)


initialize_database()


def get_all_orders():
    return get_sheet_data("Orders")


def get_order_by_id(order_id):

    orders = get_all_orders()

    for order in orders:
        if str(order["order_id"]).strip().lower() == order_id.strip().lower():
            return order

    return {"error": "Order not found."}


def has_pending_order(session_id="default"):

    return get_pending_order(session_id) is not None


def cancel_pending_order(session_id="default"):

    if not has_pending_order(session_id):
        return {"message": "There is no pending order."}

    delete_pending_order(session_id)

    return {
        "message": "Your pending order has been cancelled."
    }


def place_order(
    customer_name,
    customer_phone,
    item_name,
    quantity,
    session_id="default"
):

    from app.tools.price_tools import get_item_price
    from app.tools.inventory_tools import check_stock

    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return {"error": "Quantity must be a positive whole number."}

    if not customer_name.strip() or not customer_phone.strip():
        return {"error": "Customer name and phone number are required."}

    price_info = get_item_price(item_name)

    if "error" in price_info:
        return price_info

    stock_info = check_stock(item_name)

    if "error" in stock_info:
        return stock_info

    if stock_info["available_quantity"] < quantity:
        return {"error": "Not enough stock available."}

    total_price = quantity * price_info["price"]

    order = {
        "customer_name": customer_name.strip(),
        "customer_phone": customer_phone.strip(),
        "item_id": price_info["item_id"],
        "item_name": price_info["item"],
        "quantity": quantity,
        "unit_price": price_info["price"],
        "total_price": total_price
    }

    save_session(session_id)
    save_pending_order(session_id, order)

    return {
        "message": "Order quote prepared. Ask the customer to confirm.",
        "item_name": price_info["item"],
        "quantity": quantity,
        "unit_price": price_info["price"],
        "total_price": total_price,
        "currency": "Rs."
    }


def confirm_pending_order(session_id="default"):

    from app.tools.price_tools import get_item_price
    from app.tools.inventory_tools import check_stock
    from app.services.order_service import create_order

    order = get_pending_order(session_id)

    if order is None:
        return {"error": "No pending order to confirm."}

    price_info = get_item_price(order["item_name"])

    if "error" in price_info:
        delete_pending_order(session_id)
        return price_info

    if price_info["price"] != order["unit_price"]:
        delete_pending_order(session_id)
        return {
            "error": "Price changed. Please prepare a new quote."
        }

    stock_info = check_stock(order["item_name"])

    if "error" in stock_info:
        delete_pending_order(session_id)
        return stock_info

    if stock_info["available_quantity"] < order["quantity"]:
        delete_pending_order(session_id)
        return {
            "error": "Stock is no longer sufficient. Please prepare a new quote."
        }

    result = create_order(
        customer_name=order["customer_name"],
        customer_phone=order["customer_phone"],
        item_id=order["item_id"],
        item_name=order["item_name"],
        quantity=order["quantity"],
        unit_price=order["unit_price"]
    )

    if "error" not in result:
        delete_pending_order(session_id)

    return result
