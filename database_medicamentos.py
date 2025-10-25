import streamlit as st
from database import ejecutar_query

def obtener_medicamentos():
    query = "SELECT * FROM medicamentos ORDER BY nombre"
    return ejecutar_query(query, fetch=True) or []

def agregar_medicamento(nombre, descripcion, precio, stock, fecha_vencimiento, laboratorio):
    query = "INSERT INTO medicamentos (nombre, descripcion, precio, stock, fecha_vencimiento, laboratorio) VALUES (%s, %s, %s, %s, %s, %s)"
    return ejecutar_query(query, (nombre, descripcion, precio, stock, fecha_vencimiento, laboratorio))

def actualizar_medicamento(id, nombre, descripcion, precio, stock, fecha_vencimiento, laboratorio):
    query = "UPDATE medicamentos SET nombre = %s, descripcion = %s, precio = %s, stock = %s, fecha_vencimiento = %s, laboratorio = %s WHERE id = %s"
    return ejecutar_query(query, (nombre, descripcion, precio, stock, fecha_vencimiento, laboratorio, id))

def eliminar_medicamento(id):
    query = "DELETE FROM medicamentos WHERE id = %s"
    return ejecutar_query(query, (id,))