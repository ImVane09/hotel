from config import get_connection

def test_db_connection():
    conn = get_connection()
    if conn:
        print("Conexión exitosa a la base de datos")
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT 1;")
            resultado = cursor.fetchone()
            print("Consulta de prueba ejecutada:", resultado)
            cursor.close()
            conn.close()
        except Exception as e:
            print("Error al ejecutar la consulta:", e)
    else:
        print("No se pudo conectar a la base de datos")

if __name__ == "__main__":
    test_db_connection()
