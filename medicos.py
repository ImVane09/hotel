import streamlit as st
from database_actions import obtener_doctores, agregar_doctor, actualizar_doctor, eliminar_doctor, obtener_especialidades

def mostrar_medicos(ver_solo=False):
    st.title("👨‍⚕️ Gestión de Doctores")
    st.markdown("---")

    especialidades = obtener_especialidades()
    if not especialidades:
        st.warning("⚠️ Primero debe registrar especialidades.")
        return

    esp_dict = {esp['id']: esp['nombre'] for esp in especialidades}
    doctores = obtener_doctores()

    st.subheader("📝 Lista de Doctores")
    if doctores:
        for doctor in doctores:
            with st.container():
                col1, col2, col3, col4, col5, col6 = st.columns([1, 3, 3, 3, 1, 1])
                with col1:
                    st.markdown(f"**ID:** {doctor['id']}")
                with col2:
                    st.write(f"**{doctor['nombre']} {doctor['apellidos']}**")
                with col3:
                    st.write(doctor['contacto'] or "")
                with col4:
                    st.write(esp_dict.get(doctor['especialidad_id'], ""))
                if not ver_solo:
                    with col5:
                        if st.button("✏️", key=f"edit_doc_{doctor['id']}", help="Editar"):
                            st.session_state[f"editando_doc_{doctor['id']}"] = True
                    with col6:
                        if st.button("🗑️", key=f"eliminar_{doctor['id']}", help="Eliminar doctor"):
                            if eliminar_doctor(doctor['id']):
                                st.success(f"✅ Doctor '{doctor['nombre']} {doctor['apellidos']}' eliminado.")
                                st.rerun()
                            else:
                                st.error("❌ Error al eliminar doctor.")
                # Mostrar el formulario de edición si está activo
                if st.session_state.get(f"editando_doc_{doctor['id']}", False):
                    editar_doctor_form(doctor, esp_dict)
            st.markdown("---")
    else:
        st.info("ℹ️ No hay doctores registrados aún.")

    if not ver_solo:
        st.subheader("➕ Agregar Nuevo Doctor")
        with st.form("form_nuevo_doctor"):
            nuevo_nombre = st.text_input("👨‍⚕️ Nombre")
            nuevos_apellidos = st.text_input("👨‍⚕️ Apellidos")
            nueva_cedula = st.text_input("💳 Cédula Profesional")
            nuevo_contacto = st.text_input("📞 Contacto (Email/Teléfono)")
            especialidad_id = st.selectbox(
                "🩺 Especialidad",
                options=list(esp_dict.keys()),
                format_func=lambda x: esp_dict[x]
            )
            agregar = st.form_submit_button("Agregar Doctor")
            if agregar:
                if not nuevo_nombre.strip() or not nuevos_apellidos.strip():
                    st.warning("❗ El nombre y los apellidos no pueden estar vacíos.")
                elif any((d["nombre"].strip().lower() + " " + d["apellidos"].strip().lower()) == (nuevo_nombre.strip().lower() + " " + nuevos_apellidos.strip().lower()) for d in doctores):
                    st.error("❗ Ya existe un doctor con ese nombre.")
                else:
                    if agregar_doctor(nuevo_nombre.strip(), nuevos_apellidos.strip(), nueva_cedula.strip(), nuevo_contacto.strip(), especialidad_id):
                        st.success("✅ Doctor agregado correctamente.")
                        st.rerun()
                    else:
                        st.error("❌ Error al agregar doctor.")

def editar_doctor_form(doctor, esp_dict):
    with st.form(f"form_edit_doctor_{doctor['id']}", clear_on_submit=False):
        col1, col2 = st.columns(2)
        with col1:
            nuevo_nombre = st.text_input(
                "Nombre",
                value=doctor['nombre'],
                key=f"edit_nombre_{doctor['id']}"
            )
            nuevos_apellidos = st.text_input(
                "Apellidos",
                value=doctor['apellidos'],
                key=f"edit_apellidos_{doctor['id']}"
            )
            nueva_cedula = st.text_input(
                "Cédula Profesional",
                value=doctor['cedula_profesional'],
                key=f"edit_cedula_{doctor['id']}"
            )
        with col2:
            nuevo_contacto = st.text_input(
                "Contacto",
                value=doctor['contacto'] or "",
                key=f"edit_contacto_{doctor['id']}"
            )
            nueva_especialidad_id = st.selectbox(
                "Especialidad",
                options=list(esp_dict.keys()),
                index=list(esp_dict.keys()).index(doctor['especialidad_id']) if doctor['especialidad_id'] in esp_dict else 0,
                format_func=lambda x: esp_dict[x],
                key=f"edit_esp_{doctor['id']}"
            )
        colb1, colb2 = st.columns([1, 1])
        with colb1:
            guardar = st.form_submit_button("Guardar Cambios")
        with colb2:
            cancelar = st.form_submit_button("Cancelar")
        if guardar:
            if actualizar_doctor(
                doctor['id'],
                nuevo_nombre,
                nuevos_apellidos,
                nueva_cedula,
                nuevo_contacto,
                nueva_especialidad_id
            ):
                st.success("Doctor actualizado correctamente.")
                st.session_state[f"editando_doc_{doctor['id']}"] = False
                st.rerun()
            else:
                st.error("Error al actualizar doctor.")
        if cancelar:
            st.session_state[f"editando_doc_{doctor['id']}"] = False
            st.rerun()