import streamlit as st
from roles import autenticar_usuario
from roles import registrar_logout
from roles import crear_nuevo_usuario
from database_actions import agregar_paciente, obtener_paciente_por_id

def mostrar_login():
    """Sistema de login con roles y auditoría"""
    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False
    if "mostrar_registro" not in st.session_state:
        st.session_state.mostrar_registro = False

    if not st.session_state.autenticado:
        st.title("🏥 Sistema Médico ")
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if not st.session_state.mostrar_registro:
                with st.form("login_form"):
                    st.markdown("### 🔐 Iniciar Sesión")
                    usuario = st.text_input("👤 Usuario")
                    password = st.text_input("🔒 Contraseña", type="password")
                    
                    if st.form_submit_button(" Iniciar Sesión", use_container_width=True):
                        if usuario and password:
                            user_data = autenticar_usuario(usuario, password)
                            if user_data:
                                st.session_state.autenticado = True
                                st.success(f"✅ Bienvenido {user_data['nombre_completo']}!")
                                st.rerun()
                            else:
                                st.error("❌ Credenciales incorrectas")
                        else:
                            st.error("❌ Complete todos los campos")
                # Mensaje y botón para crear usuario
                st.markdown("---")
                st.markdown("¿No tienes cuenta?")
                if st.button("Crear usuario", use_container_width=True):
                    st.session_state.mostrar_registro = True

                st.markdown("**Usuarios :**")
                st.markdown("- admin / admin123 (Administrador)")
                st.markdown("- Doctor")
                st.markdown("- Recepcionista")
                st.markdown("- Invitado (registra como paciente)")
            
            if st.session_state.mostrar_registro:
                nuevo_usuario = crear_nuevo_usuario(permitir_roles=["invitado"])
                if nuevo_usuario:
                    username = nuevo_usuario.get("username")
                    nombre = nuevo_usuario.get("nombre_completo", username)
                    from database_actions import obtener_id_paciente_por_usuario
                    paciente_id = obtener_id_paciente_por_usuario(username)
                    if not paciente_id:
                        agregar_paciente(
                            nombre=nombre,
                            apellidos="",
                            contacto=username,
                            telefono="",
                            direccion="",
                            fecha_nacimiento=None,
                            genero="Otro",
                            seguro_medico=""
                        )
                    st.success("Usuario y paciente creados correctamente. Ahora puedes iniciar sesión.")
                    st.session_state.mostrar_registro = False

                if st.button("Volver al login"):
                    st.session_state.mostrar_registro = False

    return st.session_state.autenticado

def cerrar_sesion():
    """Cierra la sesión del usuario actual"""
    if 'usuario_actual' in st.session_state:
        registrar_logout(st.session_state.usuario_actual)
    
    # Limpiar todas las variables de sesión
    keys_to_clear = [
        'autenticado', 'usuario_actual', 'rol_usuario', 'nombre_completo',
        'user_id', 'hora_inicio_sesion'
    ] + [k for k in st.session_state.keys() if k.startswith('editando_')]
    
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]