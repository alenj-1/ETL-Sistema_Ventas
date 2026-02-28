def validate(customers, products, orders, order_details):
    errors = []

    #Unicidad de las PKs
    if customers["CustomerID"].duplicated().any():
        errors.append("Customers: CustomerID duplicado.")
    if products["ProductID"].duplicated().any():
        errors.append("Products: ProductID duplicado.")
    if orders["OrderID"].duplicated().any():
        errors.append("Orders: OrderID duplicado.")

    #Integridad de las FKs
    missing_customers = set(orders["CustomerID"]) - set(customers["CustomerID"])
    if missing_customers:
        errors.append(f"Orders -> Customers roto. Ej: {list(missing_customers)[:10]}")

    missing_orders = set(order_details["OrderID"]) - set(orders["OrderID"])
    if missing_orders:
        errors.append(f"OrderDetails -> Orders roto. Ej: {list(missing_orders)[:10]}")

    missing_products = set(order_details["ProductID"]) - set(products["ProductID"])
    if missing_products:
        errors.append(f"OrderDetails -> Products roto. Ej: {list(missing_products)[:10]}")

    #Rangos
    if (products["Price"] < 0).any():
        errors.append("Products: Price < 0 detectado.")
    if (products["Stock"] < 0).any():
        errors.append("Products: Stock < 0 detectado.")
    if (order_details["Quantity"] <= 0).any():
        errors.append("OrderDetails: Quantity <= 0 detectado.")
    if (order_details["UnitPrice"] < 0).any():
        errors.append("OrderDetails: UnitPrice < 0 detectado.")

    if errors:
        raise ValueError("La validación falló:\n- " + "\n- ".join(errors))