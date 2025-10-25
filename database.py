import streamlit as st
from config import get_connection
from mysql.connector import Error
import platform
import socket

def ejecutar_query(query, params=None, fetch=False, fetch_one=False):
    """Ejecuta una query en la base de datos con manejo de errores mejorado"""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())
            
            if fetch_one:
                result = cursor.fetchone()
                cursor.close()
                conn.close()
                return result
            elif fetch:
                result = cursor.fetchall()
                cursor.close()
                conn.close()
                return result
            else:
                conn.commit()
                affected_rows = cursor.rowcount
                cursor.close()
                conn.close()
                return affected_rows
        except Error as e:
            if conn:
                conn.close()
            st.error(f"Error en la base de datos: {e}")
            return False
    return False

def obtener_info_sistema():
    """Obtiene información del sistema operativo y red"""
    try:
        return {
            'nombre_maquina': platform.node(),
            'sistema_operativo': f"{platform.system()} {platform.release()}",
            'ip_local': socket.gethostbyname(socket.gethostname())
        }
    except:
        return {
            'nombre_maquina': 'Desconocido',
            'sistema_operativo': 'Desconocido',
            'ip_local': 'Desconocido'
        }