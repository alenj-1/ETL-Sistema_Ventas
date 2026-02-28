from pathlib import Path
from src.ETL.Extract import extract
from src.ETL.Transform import transform
from .Validate import validate
from src.ETL.Load import load_all

def main():
    customers, products, orders, order_details = extract()
    customers, products, orders, order_details, countries, cities, categories, statuses = transform(
        customers, products, orders, order_details
    )

    validate(customers, products, orders, order_details)

    counts = load_all(
        customers, products, orders, order_details,
        countries, cities, categories, statuses,
        truncate_before_load = True
    )

    print("\n Proceso ETL completado. Total de datos por tabla:")
    for k, v in counts.items():
        print(f" - {k}: {v}")

if __name__ == "__main__":
    main()