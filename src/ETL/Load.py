import pandas as pd
from sqlalchemy import create_engine, text
from src.Settings.Configuration import CONN_STR

def _engine():
    return create_engine(CONN_STR, fast_executemany = True)

def _fetch_map(engine, sql, key_col, val_col):
    df = pd.read_sql(sql, engine)
    return dict(zip(df[key_col], df[val_col]))

def load_all(customers, products, orders, order_details, countries, cities, categories, statuses,
             truncate_before_load = True):
    eng = _engine()

    conn = eng.connect()
    try:
        if truncate_before_load:
            print("Limpiando las tablas para la recarga de los datos...")
            for t in ["OrderDetails","Orders","Products","Customers","OrderStatus","Categories","Cities","Countries"]:
                conn.execute(text(f"DELETE FROM dbo.{t};"))
            conn.commit()
            print("Tablas ya limpias.")

        #---- Paises ----
        print(f"- Cargando Countries... ({len(countries)} filas)")
        countries.to_sql("Countries", conn, if_exists = "append", index = False, chunksize = 2000)
        conn.commit()
        print("Countries cargado")

        country_map = _fetch_map(eng, "SELECT CountryID, Country FROM Countries", "Country", "CountryID")

        #---- Ciudades ----
        print(f"- Cargando Cities... ({len(cities)} filas)")
        cities2 = cities.copy()
        cities2["CountryID"] = cities2["Country"].map(country_map)
        if cities2["CountryID"].isna().any():
            bad = cities2[cities2["CountryID"].isna()].head(10)
            raise ValueError(f"Cities: no se pudo mapear CountryID. Ej:\n{bad}")

        cities2 = cities2[["City","CountryID"]]
        cities2.to_sql("Cities", conn, if_exists = "append", index = False, chunksize = 2000)
        conn.commit()
        print("Cities cargado")

        cities_db = pd.read_sql("SELECT CityID, City, CountryID FROM Cities", eng)
        cities_db["key"] = cities_db["City"].astype(str) + "||" + cities_db["CountryID"].astype(str)
        city_map = dict(zip(cities_db["key"], cities_db["CityID"]))

        #---- Categorías ----
        print(f"- Cargando Categories... ({len(categories)} filas)")
        categories.to_sql("Categories", conn, if_exists = "append", index = False, chunksize=2000)
        conn.commit()
        print("Categories cargado")

        category_map = _fetch_map(eng, "SELECT CategoryID, Category FROM Categories", "Category", "CategoryID")

        #---- Status de Orden ----
        print(f"- Cargando OrderStatus... ({len(statuses)} filas)")
        statuses.to_sql("OrderStatus", conn, if_exists = "append", index = False, chunksize = 2000)
        conn.commit()
        print("OrderStatus cargado")

        status_map = _fetch_map(eng, "SELECT StatusID, Status FROM OrderStatus", "Status", "StatusID")

        #---- Clientes ----
        print(f"- Cargando Customers... ({len(customers)} filas)")
        customers2 = customers.copy()
        customers2["CountryID"] = customers2["Country"].map(country_map)
        customers2["key"] = customers2["City"].astype(str) + "||" + customers2["CountryID"].astype(str)
        customers2["CityID"] = customers2["key"].map(city_map)

        if customers2["CityID"].isna().any():
            bad = customers2[customers2["CityID"].isna()].head(10)
            raise ValueError(f"Customers: no se pudo mapear CityID. Ej:\n{bad}")

        customers2 = customers2[["CustomerID","FirstName","LastName","Email","Phone","CityID"]]
        customers2.to_sql("Customers", conn, if_exists = "append", index = False, chunksize = 2000)
        conn.commit()
        print("Customers cargado")

        #---- Productos ----
        print(f"- Cargando Products... ({len(products)} filas)")
        productos2 = products.copy()
        productos2["CategoryID"] = productos2["Category"].map(category_map)
        if productos2["CategoryID"].isna().any():
            bad = productos2[productos2["CategoryID"].isna()].head(10)
            raise ValueError(f"Products: no se pudo mapear CategoryID. Ej:\n{bad}")

        productos2 = productos2.rename(columns={"ProductName":"Product"})
        productos2 = productos2[["ProductID","Product","CategoryID","Price","Stock"]]
        productos2.to_sql("Products", conn, if_exists = "append", index = False, chunksize = 2000)
        conn.commit()
        print("Products cargado")

        #---- Ordenes ----
        print(f"- Cargando Orders... ({len(orders)} filas)")
        orders2 = orders.copy()
        orders2["StatusID"] = orders2["Status"].map(status_map)
        if orders2["StatusID"].isna().any():
            bad = orders2[orders2["StatusID"].isna()].head(10)
            raise ValueError(f"Orders: no se pudo mapear StatusID. Ej:\n{bad}")

        orders2 = orders2[["OrderID","CustomerID","OrderDate","StatusID"]]
        orders2.to_sql("Orders", conn, if_exists = "append", index = False, chunksize = 2000)
        conn.commit()
        print("Orders cargado")

        # ---- Detalles de Orden ----
        print(f"- Cargando OrderDetails... ({len(order_details)} filas)")
        orderdetails2 = order_details[["OrderID","ProductID","Quantity","UnitPrice"]].copy()
        orderdetails2.to_sql("OrderDetails", conn, if_exists = "append", index = False, chunksize = 1000)
        conn.commit()
        print("OrderDetails cargado")

        # ---- Conteo final de datos (resumen para ver cuantos datos en total) ----
        counts = {}
        for t in ["Countries","Cities","Categories","OrderStatus","Customers","Products","Orders","OrderDetails"]:
            counts[t] = conn.execute(text(f"SELECT COUNT(*) FROM dbo.{t};")).scalar()
        return counts

    finally:
        conn.close()