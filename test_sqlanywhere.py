import pyodbc

# Conexión directa al servidor SQL Anywhere 11 (sin DSN)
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
    
    # Forma correcta de probar conexión en SQL Anywhere
    cursor.execute("SELECT 1")  # No necesita tabla
    row = cursor.fetchone()
    print("✅ Conexión exitosa:", row)
    
    cursor.close()
    conn.close()
except Exception as e:
    print("❌ Error al conectar:", e)
