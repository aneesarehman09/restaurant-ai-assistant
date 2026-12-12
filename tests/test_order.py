from app.services.order_service import create_order

result = create_order(
    customer_name="Test Customer",
    customer_phone="03000000000",
    item_id="F001",
    item_name="Zinger Burger",
    quantity=1,
    unit_price=450
)

print("Order Result:")
print(result)