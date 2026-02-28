import pandas as pd

def _clean_text(s: pd.Series) -> pd.Series:
    return (
        s.astype("string")
         .str.strip()
         .str.replace(r"\s+", " ", regex = True)
    )

def transform(customers, products, orders, order_details):
    #---- Clientes ----
    customers = customers.copy()
    customers["FirstName"] = _clean_text(customers["FirstName"])
    customers["LastName"] = _clean_text(customers["LastName"])
    customers["Email"] = _clean_text(customers["Email"]).replace({"<NA>": None})
    customers["Phone"] = _clean_text(customers["Phone"]).replace({"<NA>": None})
    customers["City"] = _clean_text(customers["City"])
    customers["Country"] = _clean_text(customers["Country"])

    customers = customers.dropna(subset = ["CustomerID","FirstName","LastName","City","Country"])
    customers = customers.drop_duplicates(subset = ["CustomerID"])

    #---- Productos ----
    products = products.copy()
    products["ProductName"] = _clean_text(products["ProductName"])
    products["Category"] = _clean_text(products["Category"])
    products["Price"] = pd.to_numeric(products["Price"], errors = "coerce").round(2)
    products["Stock"] = pd.to_numeric(products["Stock"], errors = "coerce")

    products = products.dropna(subset = ["ProductID","ProductName","Category","Price","Stock"])
    products = products.drop_duplicates(subset = ["ProductID"])

    #---- Ordenes ----
    orders = orders.copy()
    orders["Status"] = _clean_text(orders["Status"])
    orders["OrderDate"] = pd.to_datetime(orders["OrderDate"], errors = "coerce").dt.date

    orders = orders.dropna(subset = ["OrderID","CustomerID","OrderDate","Status"])
    orders = orders.drop_duplicates(subset = ["OrderID"])

    #---- Detalles de Orden ----
    order_details = order_details.copy()
    order_details["Quantity"] = pd.to_numeric(order_details["Quantity"], errors = "coerce")
    order_details["TotalPrice"] = pd.to_numeric(order_details["TotalPrice"], errors = "coerce").round(2)

    order_details = order_details.dropna(subset = ["OrderID","ProductID","Quantity","TotalPrice"])
    order_details = order_details[order_details["Quantity"] > 0]
    order_details["UnitPrice"] = (order_details["TotalPrice"] / order_details["Quantity"]).round(2)

    #---- Dimensiones ----
    countries = customers[["Country"]].drop_duplicates().sort_values("Country").reset_index(drop = True)
    cities = customers[["City","Country"]].drop_duplicates().sort_values(["Country","City"]).reset_index(drop = True)
    categories = products[["Category"]].drop_duplicates().sort_values("Category").reset_index(drop = True)
    statuses = orders[["Status"]].drop_duplicates().sort_values("Status").reset_index(drop = True)

    return customers, products, orders, order_details, countries, cities, categories, statuses