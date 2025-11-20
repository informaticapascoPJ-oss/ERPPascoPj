import pyodbc

connection_string = (
    "Driver=SQL Anywhere 11;"
    "ENG=srv11_Testing;"
    "DBN=sij11_001_29_01;"
    "UID=dba;"
    "PWD=sql;"
    "LINKS=tcpip(host=172.17.160.62;port=7000);"
)

try:
    conn = pyodbc.connect(connection_string)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM instancia")  # Trae todos los registros
    rows = cursor.fetchall()

    if not rows:
        print("⚠️ La tabla 'sede' está vacía.")
    else:
        col_names = [desc[0] for desc in cursor.description]
        print("✅ Columnas:", col_names)
        for row in rows:
            print(row)
    
    cursor.close()
    conn.close()

except Exception as e:
    print("❌ Error al consultar 'sede':", e)
