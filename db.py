import pyodbc

SERVER = r"BATTLESTATION"
DATABASE = "FabricaPiese"
DRIVER = "ODBC Driver 18 for SQL Server"

def get_connection():
    conn_str = f"DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};Trusted_Connection=yes;TrustServerCertificate=yes"
    return pyodbc.connect(conn_str)

if __name__ == "__main__":
    conn = None
    try:
        conn = get_connection()
        print(f"Conexiunea la {DATABASE} s-a realizat cu succes!")
    except Exception as e:
        print(f"Eroare la conectare: {e}")
    finally:
        if conn is not None:
            conn.close()
            print(f"Conexiunea la {DATABASE} s-a inchis!")