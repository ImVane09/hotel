import streamlit as st
from auth import mostrar_login
from pacientes import mostrar_pacientes
from medicos import mostrar_medicos
from citas import mostrar_citas
from especialidades import mostrar_especialidades
from medicamentos import mostrar_medicamentos
from historiales import mostrar_historiales
from reportes import mostrar_reportes
from dashboard import mostrar_dashboard
from roles import mostrar_gestion_usuarios, verificar_permiso
from auditoria import mostrar_auditoria

def main():
    st.set_page_config(
        page_title="Sistema Médico",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    st.markdown("""
    <style>
    .main-header {
        font-size: 2rem;
        color: #2E8B57;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sidebar .sidebar-content {
        background-color: #f0f8f0;
    }
    </style>
    """, unsafe_allow_html=True)

    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False

    if not st.session_state.autenticado:
        mostrar_login()
        return

    # Sidebar solo para info de usuario y cerrar sesión
    with st.sidebar:
        st.markdown("# 🏥 Sistema Médico")
        st.markdown("---")
        usuario = st.session_state.get("usuario_actual", "Desconocido")
        nombre = st.session_state.get("nombre_completo", "")
        rol = st.session_state.get("rol_usuario", "invitado").lower()
        st.markdown(f"**👤 Usuario:** {usuario} ({nombre})")
        st.markdown(f"**🔑 Rol:** {rol.capitalize()}")
        st.markdown("---")
        if st.button("🚪 Cerrar Sesión", use_container_width=True):
            st.session_state.autenticado = False
            keys_to_clear = [k for k in st.session_state.keys() if k.startswith('editando_') or k.startswith('edit_')]
            for key in keys_to_clear:
                del st.session_state[key]
            st.rerun()

    # Define las pestañas según el rol
    if rol == "administrador":
        tabs = [
            "📊 Dashboard",
            "📋 Pacientes",
            "👨‍⚕️ Doctores",
            "🩺 Especialidades",
            "📅 Citas",
            "💊 Medicamentos",
            "📜 Historiales",
            "📊 Reportes",
            "👥 Gestión de Usuarios",
            "🕵️ Auditoría"
        ]
    elif rol == "medico":
        tabs = [
            "📊 Dashboard",
            "📋 Pacientes",
            "👨‍⚕️ Doctores",
            "🩺 Especialidades",
            "📅 Citas",
            "💊 Medicamentos",
            "📜 Historiales",
            "📊 Reportes"
        ]
    elif rol == "recepcionista":
        tabs = [
            "📊 Dashboard",
            "📋 Pacientes",
            "👨‍⚕️ Doctores",
            "🩺 Especialidades",
            "📅 Citas",
            "💊 Medicamentos",
            "📜 Historiales",
            "📊 Reportes"
        ]
    else:  # paciente/invitado
        tabs = [
            "👨‍⚕️ Doctores",
            "🩺 Especialidades",
            "📅 Citas",
            "💊 Medicamentos",
            "📜 Historiales",
            "📊 Reportes"
        ]

    tab_objs = st.tabs(tabs)

    # Muestra el contenido según la pestaña seleccionada y el rol
    for i, tab in enumerate(tabs):
        with tab_objs[i]:
            if tab == "📊 Dashboard":
                mostrar_dashboard()
            elif tab == "📋 Pacientes":
                mostrar_pacientes()
            elif tab == "👨‍⚕️ Doctores":
                mostrar_medicos(ver_solo=(rol != "administrador"))
            elif tab == "🩺 Especialidades":
                mostrar_especialidades(ver_solo=(rol != "administrador"))
            elif tab == "📅 Citas":
                mostrar_citas()
            elif tab == "💊 Medicamentos":
                mostrar_medicamentos(ver_solo=(rol != "administrador"))
            elif tab == "📜 Historiales":
                mostrar_historiales()
            elif tab == "📊 Reportes":
                mostrar_reportes()
            elif tab == "👥 Gestión de Usuarios" and rol == "administrador":
                mostrar_gestion_usuarios()
            elif tab == "🕵️ Auditoría" and rol == "administrador":
                mostrar_auditoria()
            else:
                st.info("No tienes permisos para esta sección.")

if __name__ == "__main__":
    main()