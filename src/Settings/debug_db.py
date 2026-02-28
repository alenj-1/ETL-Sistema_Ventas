from sqlalchemy import create_engine, text
from .Configuration import CONN_STR

print("CONN_STR =", CONN_STR)

eng = create_engine(CONN_STR)

with eng.connect() as conn:
    server = conn.execute(text("SELECT @@SERVERNAME")).scalar()
    db = conn.execute(text("SELECT DB_NAME()")).scalar()
    print("Python está conectado a:", server, "| BD:", db)