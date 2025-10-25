import streamlit as st
from database import ejecutar_query

# Pacientes
def obtener_pacientes():
    query = "SELECT * FROM pacientes ORDER BY nombre"
    return ejecutar_query(query, fetch=True) or []

def agregar_paciente(nombre, apellidos, contacto, telefono, direccion, fecha_nacimiento, genero, seguro_medico):
    query = """
        INSERT INTO pacientes (nombre, apellidos, contacto, telefono, direccion, fecha_nacimiento, genero, seguro_medico)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    return ejecutar_query(query, (nombre, apellidos, contacto, telefono, direccion, fecha_nacimiento, genero, seguro_medico))

def actualizar_paciente(id, nombre, apellidos, contacto, telefono, direccion, fecha_nacimiento, genero, seguro_medico):
    query = """
        UPDATE pacientes
        SET nombre = %s, apellidos = %s, contacto = %s, telefono = %s, direccion = %s, fecha_nacimiento = %s, genero = %s, seguro_medico = %s
        WHERE id = %s
    """
    return ejecutar_query(query, (nombre, apellidos, contacto, telefono, direccion, fecha_nacimiento, genero, seguro_medico, id))

def eliminar_paciente(id):
    query = "DELETE FROM pacientes WHERE id = %s"
    return ejecutar_query(query, (id,))

def obtener_paciente_por_id(id):
    query = "SELECT * FROM pacientes WHERE id = %s"
    result = ejecutar_query(query, (id,), fetch=True)
    return result[0] if result else None

def obtener_id_paciente_por_usuario(username):
    # Busca el paciente cuyo contacto coincida con el username del usuario logueado
    query = "SELECT id FROM pacientes WHERE contacto = %s"
    result = ejecutar_query(query, (username,), fetch=True)
    return result[0]['id'] if result else None

# Médicos
def obtener_doctores():
    query = """
    SELECT d.id, d.nombre, d.apellidos, d.cedula_profesional, d.contacto, d.telefono, d.direccion, d.salario, e.nombre as especialidad_nombre, d.especialidad_id
    FROM doctores d
    LEFT JOIN especialidades e ON d.especialidad_id = e.id
    ORDER BY d.nombre
    """
    return ejecutar_query(query, fetch=True) or []

def agregar_doctor(nombre, apellidos, cedula_profesional, contacto, especialidad_id):
    query = "INSERT INTO doctores (nombre, apellidos, cedula_profesional, contacto, especialidad_id) VALUES (%s, %s, %s, %s, %s)"
    return ejecutar_query(query, (nombre, apellidos, cedula_profesional, contacto, especialidad_id))

def actualizar_doctor(id, nombre, apellidos, cedula_profesional, contacto, especialidad_id):
    query = "UPDATE doctores SET nombre = %s, apellidos = %s, cedula_profesional = %s, contacto = %s, especialidad_id = %s WHERE id = %s"
    return ejecutar_query(query, (nombre, apellidos, cedula_profesional, contacto, especialidad_id, id))

def eliminar_doctor(id):
    query = "DELETE FROM doctores WHERE id = %s"
    return ejecutar_query(query, (id,))

# Especialidades
def obtener_especialidades():
    query = "SELECT * FROM especialidades ORDER BY nombre"
    return ejecutar_query(query, fetch=True) or []

def agregar_especialidad(nombre):
    query = "INSERT INTO especialidades (nombre) VALUES (%s)"
    return ejecutar_query(query, (nombre,))

def actualizar_especialidad(id, nombre):
    query = "UPDATE especialidades SET nombre = %s WHERE id = %s"
    return ejecutar_query(query, (nombre, id))

def eliminar_especialidad(id):
    query = "DELETE FROM especialidades WHERE id = %s"
    return ejecutar_query(query, (id,))

# Citas
def obtener_citas():
    query = """
    SELECT c.id, c.fecha, c.motivo,
           p.nombre as paciente_nombre, p.id as paciente_id,
           d.nombre as doctor_nombre, d.id as doctor_id,
           e.nombre as especialidad_nombre
    FROM citas c
    LEFT JOIN pacientes p ON c.paciente_id = p.id
    LEFT JOIN doctores d ON c.doctor_id = d.id
    LEFT JOIN especialidades e ON d.especialidad_id = e.id
    ORDER BY c.fecha DESC
    """
    return ejecutar_query(query, fetch=True) or []

def agregar_cita(paciente_id, doctor_id, fecha, motivo):
    query = "INSERT INTO citas (paciente_id, doctor_id, fecha, motivo) VALUES (%s, %s, %s, %s)"
    return ejecutar_query(query, (paciente_id, doctor_id, fecha, motivo))

def actualizar_cita(id, paciente_id, doctor_id, fecha, motivo):
    query = "UPDATE citas SET paciente_id = %s, doctor_id = %s, fecha = %s, motivo = %s WHERE id = %s"
    return ejecutar_query(query, (paciente_id, doctor_id, fecha, motivo, id))

def eliminar_cita(id):
    query = "DELETE FROM citas WHERE id = %s"
    return ejecutar_query(query, (id,))

# Roles
def obtener_roles():
    query = "SELECT * FROM roles ORDER BY nombre"
    return ejecutar_query(query, fetch=True) or []

# Dashboard
def obtener_estadisticas():
    stats = {}
    query = "SELECT COUNT(*) as total FROM pacientes"
    result = ejecutar_query(query, fetch=True)
    stats['total_pacientes'] = result[0]['total'] if result else 0

    query = "SELECT COUNT(*) as total FROM doctores"
    result = ejecutar_query(query, fetch=True)
    stats['total_doctores'] = result[0]['total'] if result else 0

    query = "SELECT COUNT(*) as total FROM especialidades"
    result = ejecutar_query(query, fetch=True)
    stats['total_especialidades'] = result[0]['total'] if result else 0

    query = "SELECT COUNT(*) as total FROM citas"
    result = ejecutar_query(query, fetch=True)
    stats['total_citas'] = result[0]['total'] if result else 0

    query = "SELECT COUNT(*) as total FROM citas WHERE fecha >= NOW() AND fecha <= DATE_ADD(NOW(), INTERVAL 7 DAY)"
    result = ejecutar_query(query, fetch=True)
    stats['citas_proximas'] = result[0]['total'] if result else 0

    return stats

# Medicamentos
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

# Historiales
def obtener_historiales_por_paciente(paciente_id):
    query = """
    SELECT h.id, h.diagnostico, h.tratamiento, h.medicamentos, h.observaciones, h.fecha_consulta, d.nombre as doctor_nombre
    FROM historiales_medicos h
    JOIN doctores d ON h.doctor_id = d.id
    WHERE h.paciente_id = %s
    ORDER BY h.fecha_consulta DESC
    """
    return ejecutar_query(query, (paciente_id,), fetch=True) or []

def agregar_historial(paciente_id, cita_id, doctor_id, diagnostico, tratamiento, medicamentos, observaciones):
    query = """
    INSERT INTO historiales_medicos (paciente_id, cita_id, doctor_id, diagnostico, tratamiento, medicamentos, observaciones)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    return ejecutar_query(query, (paciente_id, cita_id, doctor_id, diagnostico, tratamiento, medicamentos, observaciones))