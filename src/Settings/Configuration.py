from pathlib import Path
from urllib.parse import quote_plus

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_CSVS = BASE_DIR / "Data" / "CSVs"

DB_NAME = "Sistema_Ventas"
SERVER = r"LAPTOP-GB9DNTSH\SQLEXPRESS"
DRIVER = "ODBC Driver 18 for SQL Server"

odbc_str = (
    f"DRIVER={{{DRIVER}}};"
    f"SERVER={SERVER};"
    f"DATABASE={DB_NAME};"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

CONN_STR = "mssql+pyodbc:///?odbc_connect=" + quote_plus(odbc_str)

