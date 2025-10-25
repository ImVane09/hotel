import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd
import hashlib
import json
from datetime import datetime
import platform
import socket

# Configuración de la base de datos
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "mysql123",
    "database": "sistema_medico",
    "charset": "utf8mb4",
    "autocommit": True,
    "raise_on_warnings": True
}

# Configuración de la aplicación
APP_CONFIG = {
    "nombre_sistema": "Sistema Médico Integral",
    "version": "2.0.0",
    "desarrollador": "Equipo de Desarrollo",
    "max_intentos_login": 3,
    "timeout_sesion": 30,  # minutos
    "registrar_auditoria": True
}

def get_connection():
    """Establece conexión con la base de datos"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        st.error(f"Error conectando a MySQL: {e}")
        return None

def test_connection():
    """Prueba la conexión a la base de datos"""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            conn.close()
            return True
        except Error as e:
            st.error(f"Error en la prueba de conexión: {e}")
            return False
    return False