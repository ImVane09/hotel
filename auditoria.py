import streamlit as st
from datetime import datetime
import socket
from database import ejecutar_query
import pandas as pd

def obtener_info_cliente():
    """Obtiene información del cliente para auditoría"""
    try:
        user_agent = st.context.headers.get("user-agent", "Desconocido")
        forwarded_for = st.context.headers.get("x-forwarded-for")
        if forwarded_for:
            client_ip = forwarded_for.split(',')[0].strip()
        else:
            client_ip = st.context.headers.get("x-real-ip", "127.0.0.1")
        try:
            hostname = socket.gethostname()
        except:
            hostname = "Streamlit-Server"
        return {
            'ip_cliente': client_ip,
            'navegador': user_agent,
            'nombre_maquina': hostname
        }
    except Exception:
        return {
            'ip_cliente': '127.0.0.1',
            'navegador': 'Desconocido',
            'nombre_maquina': 'Servidor-Web'
        }

def registrar_accion_auditoria(usuario, accion, tabla, descripcion, hora_inicio=None, hora_salida=None):
    """Registra una acción en la bitácora de auditoría"""
    try:
        info_cliente = obtener_info_cliente()
        # Busca el usuario en sesión para obtener su id y nombre completo
        user_id = st.session_state.get('user_id')
        nombre_usuario = st.session_state.get('nombre_completo', usuario)
        query = """
        INSERT INTO bitacora_auditoria (
            usuario_id, username, nombre_usuario, hora_inicio, hora_salida,
            navegador, ip_address, nombre_maquina,
            tabla_afectada, tipo_accion, descripcion_accion, fecha_accion
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            user_id,
            usuario,
            nombre_usuario,
            hora_inicio,
            hora_salida,
            info_cliente['navegador'][:200],
            info_cliente['ip_cliente'],
            info_cliente['nombre_maquina'],
            tabla,
            accion,
            descripcion,
            datetime.now()
        )
        return ejecutar_query(query, params)
    except Exception as e:
        st.error(f"Error al registrar auditoría: {e}")
        return False

def registrar_login(usuario):
    """Registra el inicio de sesión"""
    info_cliente = obtener_info_cliente()
    descripcion = f"Usuario {usuario} inició sesión desde IP {info_cliente['ip_cliente']}"
    registrar_accion_auditoria(usuario, "LOGIN", "sistema", descripcion, hora_inicio=datetime.now())
    st.session_state.hora_inicio_sesion = datetime.now()

def registrar_logout(usuario):
    """Registra el cierre de sesión"""
    hora_inicio = st.session_state.get('hora_inicio_sesion')
    hora_salida = datetime.now()
    descripcion = f"Usuario {usuario} cerró sesión. Tiempo de sesión: {hora_salida - hora_inicio if hora_inicio else 'N/A'}"
    registrar_accion_auditoria(usuario, "LOGOUT", "sistema", descripcion, hora_inicio=hora_inicio, hora_salida=hora_salida)

def obtener_logs_auditoria(limit=100):
    """Obtiene los logs de auditoría"""
    query = """
    SELECT * FROM bitacora_auditoria 
    ORDER BY fecha_accion DESC 
    LIMIT %s
    """
    return ejecutar_query(query, (limit,), fetch=True) or []

def mostrar_auditoria():
    """Interfaz para mostrar la auditoría (solo para administradores)"""
    if not es_usuario_admin():
        st.error("❌ Acceso denegado. Solo administradores pueden ver la auditoría.")
        return

    st.title("🔍 Auditoría del Sistema")
    st.markdown("---")

    # Filtros
    col1, col2, col3 = st.columns(3)
    with col1:
        usuario_filtro = st.text_input("🔍 Filtrar por usuario")
    with col2:
        accion_filtro = st.selectbox(
            "🎯 Filtrar por acción",
            ["Todas", "LOGIN", "LOGOUT", "CREATE", "UPDATE", "DELETE"]
        )
    with col3:
        limite_registros = st.selectbox(
            "📊 Mostrar registros",
            [50, 100, 200, 500],
            index=1
        )

    # Obtener logs
    logs = obtener_logs_auditoria(limite_registros)

    # Aplicar filtros
    if usuario_filtro:
        logs = [log for log in logs if usuario_filtro.lower() in (log.get('username') or '').lower()]
    if accion_filtro != "Todas":
        logs = [log for log in logs if log.get('tipo_accion') == accion_filtro]

    if logs:
        st.subheader(f"📋 Registros de Auditoría ({len(logs)} registros)")
        # Estadísticas rápidas
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            logins = len([l for l in logs if l.get('tipo_accion') == 'LOGIN'])
            st.metric("🔐 Inicios de Sesión", logins)
        with col2:
            creates = len([l for l in logs if l.get('tipo_accion') == 'CREATE'])
            st.metric("➕ Creaciones", creates)
        with col3:
            updates = len([l for l in logs if l.get('tipo_accion') == 'UPDATE'])
            st.metric("✏️ Actualizaciones", updates)
        with col4:
            deletes = len([l for l in logs if l.get('tipo_accion') == 'DELETE'])
            st.metric("🗑️ Eliminaciones", deletes)
        st.markdown("---")
        # Tabla de logs con paginación
        logs_por_pagina = 20
        total_paginas = (len(logs) - 1) // logs_por_pagina + 1
        if total_paginas > 1:
            pagina_actual = st.selectbox(
                "📑 Página",
                range(1, total_paginas + 1),
                key="pagina_auditoria"
            )
        else:
            pagina_actual = 1
        inicio = (pagina_actual - 1) * logs_por_pagina
        fin = inicio + logs_por_pagina
        logs_pagina = logs[inicio:fin]
        # Mostrar logs
        for log in logs_pagina:
            with st.expander(
                f"🕐 {log.get('fecha_accion')} - {log.get('username')} - {log.get('tipo_accion')} en {log.get('tabla_afectada')}"
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**👤 Usuario:** {log.get('username')}")
                    st.write(f"**📝 Nombre:** {log.get('nombre_usuario')}")
                    st.write(f"**📅 Hora Inicio:** {log.get('hora_inicio')}")
                    st.write(f"**📅 Hora Salida:** {log.get('hora_salida')}")
                    st.write(f"**🎯 Acción:** {log.get('tipo_accion')}")
                    st.write(f"**📊 Tabla:** {log.get('tabla_afectada')}")
                with col2:
                    st.write(f"**🌐 IP Cliente:** {log.get('ip_address')}")
                    st.write(f"**💻 Máquina:** {log.get('nombre_maquina')}")
                    navegador = log.get('navegador') or "Desconocido"
                    st.write(f"**🔍 Navegador:** {navegador[:50]}...")
                st.write(f"**📝 Descripción:** {log.get('descripcion_accion')}")
    else:
        st.info("📭 No hay registros de auditoría que coincidan con los filtros")

def es_usuario_admin():
    """Verifica si el usuario actual es administrador"""
    return st.session_state.get('rol_usuario') == 'administrador'