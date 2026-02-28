import pandas as pd
from src.Settings.Configuration import DATA_CSVS

def extract():
    customers = pd.read_csv(DATA_CSVS / "customers.csv")
    products = pd.read_csv(DATA_CSVS / "products.csv")
    orders = pd.read_csv(DATA_CSVS / "orders.csv")
    order_details = pd.read_csv(DATA_CSVS / "order_details.csv")
    return customers, products, orders, order_details