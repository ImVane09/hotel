import streamlit as st
from database import ejecutar_query
import hashlib
from auditoria import registrar_accion_auditoria, registrar_login

# Definición de roles y permisos
ROLES_PERMISOS = {
    'administrador': {
        'nombre': 'Administrador',
        'permisos': ['CREATE', 'READ', 'UPDATE', 'DELETE', 'AUDIT', 'MANAGE_USERS'],
        'descripcion': 'Acceso completo al sistema'
    },
    'medico': {
        'nombre': 'Médico',
        'permisos': ['READ', 'UPDATE', 'CREATE_CITAS'],
        'descripcion': 'Puede ver pacientes, crear citas y actualizar información médica'
    },
    'recepcionista': {
        'nombre': 'Recepcionista',
        'permisos': ['READ', 'CREATE', 'UPDATE'],
        'descripcion': 'Puede gestionar pacientes y citas, sin acceso a auditoría'
    },
    'invitado': {
        'nombre': 'Invitado',
        'permisos': ['READ'],
        'descripcion': 'Solo lectura de información básica'
    }
}

def crear_usuario(username, password, rol_id, nombre_completo, email):
    """Crea un nuevo usuario en el sistema"""
    query = """
    INSERT INTO usuarios (username, password, email, nombre_completo, rol_id, activo)
    VALUES (%s, SHA2(%s, 256), %s, %s, %s, TRUE)
    """
    success = ejecutar_query(query, (username, password, email, nombre_completo, rol_id))
    if success:
        registrar_accion_auditoria(
            st.session_state.get('usuario_actual', 'sistema'),
            'CREATE',
            'usuarios',
            f'Creado usuario {username} con rol ID {rol_id}'
        )
    return success

def autenticar_usuario(username, password):
    """Autentica un usuario"""
    query = """
    SELECT u.id, u.username, u.email, r.nombre as rol, u.nombre_completo, u.activo
    FROM usuarios u
    JOIN roles r ON u.rol_id = r.id
    WHERE u.username = %s AND u.password = SHA2(%s, 256) AND u.activo = TRUE
    """
    result = ejecutar_query(query, (username, password), fetch=True)
    if result:
        user = result[0]
        st.session_state.usuario_actual = user['username']
        # Si el rol es invitado, lo tratamos como paciente en la sesión
        if user['rol'].lower() == "invitado":
            st.session_state.rol_usuario = "paciente"
        else:
            st.session_state.rol_usuario = user['rol'].lower()
        st.session_state.nombre_completo = user['nombre_completo']
        st.session_state.user_id = user['id']
        st.session_state.email = user['email']
        registrar_login(user['username'])
        return user
    return None

def registrar_logout(usuario):
    """Registra el cierre de sesión"""
    if 'hora_inicio_sesion' in st.session_state:
        from datetime import datetime
        tiempo_sesion = datetime.now() - st.session_state.hora_inicio_sesion
        descripcion = f"Usuario {usuario} cerró sesión. Tiempo de sesión: {tiempo_sesion}"
    else:
        descripcion = f"Usuario {usuario} cerró sesión"
    registrar_accion_auditoria(usuario, "LOGOUT", "sistema", descripcion)

def verificar_permiso(permiso_requerido):
    """Verifica si el usuario actual tiene el permiso requerido"""
    rol_actual = st.session_state.get('rol_usuario')
    if not rol_actual:
        return False
    permisos_rol = ROLES_PERMISOS.get(rol_actual, {}).get('permisos', [])
    return permiso_requerido in permisos_rol

def obtener_usuarios():
    """Obtiene todos los usuarios del sistema"""
    query = """
    SELECT u.id, u.username, u.email, r.nombre as rol, r.id as rol_id, u.nombre_completo, u.activo, u.fecha_creacion
    FROM usuarios u
    JOIN roles r ON u.rol_id = r.id
    ORDER BY u.username
    """
    return ejecutar_query(query, fetch=True) or []

def actualizar_usuario(user_id, username, rol_id, nombre_completo, email, activo):
    """Actualiza un usuario"""
    query = """
    UPDATE usuarios
    SET username = %s, rol_id = %s, nombre_completo = %s, email = %s, activo = %s
    WHERE id = %s
    """
    success = ejecutar_query(query, (username, rol_id, nombre_completo, email, activo, user_id))
    if success:
        registrar_accion_auditoria(
            st.session_state.get('usuario_actual'),
            'UPDATE',
            'usuarios',
            f'Actualizado usuario {username} (ID: {user_id})'
        )
    return success

def eliminar_usuario(user_id):
    """Elimina un usuario del sistema"""
    query = "DELETE FROM usuarios WHERE id = %s"
    success = ejecutar_query(query, (user_id,))
    if success:
        registrar_accion_auditoria(
            st.session_state.get('usuario_actual'),
            'DELETE',
            'usuarios',
            f'Eliminado usuario ID: {user_id}'
        )
    return success

def mostrar_gestion_usuarios():
    """Interfaz para gestión de usuarios (solo administradores)"""
    if not verificar_permiso('MANAGE_USERS'):
        st.error("❌ No tienes permisos para gestionar usuarios")
        return
    st.title("👥 Gestión de Usuarios")
    st.markdown("---")
    tab1, tab2 = st.tabs(["📋 Lista de Usuarios", "➕ Crear Usuario"])
    with tab1:
        mostrar_lista_usuarios()
    with tab2:
        crear_nuevo_usuario()

def mostrar_lista_usuarios():
    """Muestra la lista de usuarios en filas con filtro y botones de editar/eliminar y edición en línea"""
    usuarios = obtener_usuarios()
    if not usuarios:
        st.info("No hay usuarios registrados")
        return

    st.subheader("Usuarios del Sistema")
    filtro = st.text_input("🔍 Buscar usuario por nombre, correo o nombre completo", "")
    if filtro:
        usuarios = [
            u for u in usuarios if
            filtro.lower() in u['username'].lower() or
            filtro.lower() in u['nombre_completo'].lower() or
            filtro.lower() in (u['email'] or '').lower()
        ]

    if not usuarios:
        st.warning("No se encontraron usuarios con ese criterio.")
        return

    # Encabezados de la tabla visual
    cols = st.columns([2, 2, 2, 1, 1])
    cols[0].markdown("**Usuario**")
    cols[1].markdown("**Nombre Completo**")
    cols[2].markdown("**Correo**")
    cols[3].markdown("**Editar**")
    cols[4].markdown("**Eliminar**")

    for usuario in usuarios:
        key_prefix = f"user_{usuario['id']}"
        if st.session_state.get("editando_usuario_id") == usuario['id']:
            # Formulario de edición en línea
            cols = st.columns([2, 2, 2, 1, 1])
            with cols[0]:
                nuevo_username = st.text_input("👤", value=usuario['username'], key=f"{key_prefix}_username")
            with cols[1]:
                nuevo_nombre = st.text_input("📝", value=usuario['nombre_completo'], key=f"{key_prefix}_nombre")
            with cols[2]:
                nuevo_email = st.text_input("📧", value=usuario['email'], key=f"{key_prefix}_email")
            from database_actions import obtener_roles
            roles = obtener_roles()
            rol_options = {r['id']: r['nombre'] for r in roles}
            with cols[3]:
                nuevo_rol_id = st.selectbox(
                    "Rol",
                    options=list(rol_options.keys()),
                    index=list(rol_options.keys()).index(usuario['rol_id']),
                    format_func=lambda x: rol_options[x],
                    key=f"{key_prefix}_rol"
                )
            with cols[4]:
                nuevo_activo = st.checkbox("Activo", value=usuario['activo'], key=f"{key_prefix}_activo")
            colA, colB = st.columns(2)
            with colA:
                guardar = st.button("💾 Guardar", key=f"{key_prefix}_guardar")
            with colB:
                cancelar = st.button("❌ Cancelar", key=f"{key_prefix}_cancelar")
            if guardar:
                if actualizar_usuario(usuario['id'], nuevo_username, nuevo_rol_id, nuevo_nombre, nuevo_email, nuevo_activo):
                    st.success("Usuario actualizado correctamente")
                    st.session_state.editando_usuario_id = None
                    st.rerun()
                else:
                    st.error("Error al actualizar usuario")
            if cancelar:
                st.session_state.editando_usuario_id = None
                st.rerun()
        else:
            cols = st.columns([2, 2, 2, 1, 1])
            cols[0].write(usuario['username'])
            cols[1].write(usuario['nombre_completo'])
            cols[2].write(usuario['email'])
            editar = cols[3].button("✏️", key=f"edit_user_{usuario['id']}", help="Editar")
            eliminar = cols[4].button("🗑️", key=f"del_user_{usuario['id']}", help="Eliminar")
            if editar:
                st.session_state.editando_usuario_id = usuario['id']
                st.rerun()
            if eliminar:
                if eliminar_usuario(usuario['id']):
                    st.success("Usuario eliminado correctamente")
                    st.rerun()

def crear_nuevo_usuario(permitir_roles=None):
    """Formulario para crear nuevo usuario. Si permitir_roles se pasa, solo muestra esos roles."""
    st.subheader("➕ Crear Nuevo Usuario")
    with st.form("form_nuevo_usuario"):
        col1, col2 = st.columns(2)
        with col1:
            username = st.text_input("👤 Nombre de Usuario")
            nombre_completo = st.text_input("📝 Nombre Completo")
            email = st.text_input("📧 Correo Electrónico")
        with col2:
            password = st.text_input("🔒 Contraseña", type="password")
            confirm_password = st.text_input("🔒 Confirmar Contraseña", type="password")
        from database_actions import obtener_roles
        roles = obtener_roles()
        # Filtra los roles si se pasa permitir_roles
        if permitir_roles:
            roles = [r for r in roles if r['nombre'].lower() in permitir_roles]
        rol_options = {r['id']: r['nombre'] for r in roles}
        rol_id = st.selectbox(
            "👔 Rol",
            options=list(rol_options.keys()),
            format_func=lambda x: rol_options[x]
        )
        if st.form_submit_button("💾 Crear Usuario", use_container_width=True):
            if not all([username, password, nombre_completo, email]):
                st.error("❌ Todos los campos son obligatorios")
            elif password != confirm_password:
                st.error("❌ Las contraseñas no coinciden")
            elif len(password) < 4:
                st.error("❌ La contraseña debe tener al menos 4 caracteres")
            else:
                # Verifica si el usuario ya existe
                usuarios = obtener_usuarios()
                existe = any(u['username'] == username or (u['email'] and u['email'] == email) for u in usuarios)
                if existe:
                    st.error("❌ El usuario o correo ya fue creado.")
                elif crear_usuario(username, password, rol_id, nombre_completo, email):
                    # Sincroniza con paciente si es invitado
                    from database_actions import obtener_id_paciente_por_usuario, agregar_paciente
                    # Si el rol es invitado, crea paciente
                    rol_nombre = [r['nombre'].lower() for r in roles if r['id'] == rol_id][0]
                    if rol_nombre == "invitado":
                        paciente_id = obtener_id_paciente_por_usuario(username)
                        if not paciente_id:
                            agregar_paciente(
                                nombre=nombre_completo,
                                apellidos="",
                                contacto=username,
                                telefono="",
                                direccion="",
                                fecha_nacimiento=None,
                                genero="Otro",
                                seguro_medico=""
                            )
                    st.success(f"✅ Usuario {username} creado exitosamente")
                    st.rerun()
                else:
                    st.error("❌ Error al crear usuario.")