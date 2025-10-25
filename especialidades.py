import streamlit as st
from database_actions import obtener_especialidades, agregar_especialidad, actualizar_especialidad, eliminar_especialidad
import pandas as pd

def mostrar_especialidades(ver_solo=False):
    st.title("🩺 Gestión de Especialidades")
    st.markdown("---")

    if ver_solo:
        especialidades = obtener_especialidades()
        st.subheader("Especialidades Registradas")
        if especialidades:
            df = pd.DataFrame(especialidades)
            st.dataframe(df[["id", "nombre"]], use_container_width=True)
        else:
            st.info("No hay especialidades registradas")
        return

    tab1, tab2 = st.tabs(["📋 Lista de Especialidades", "➕ Agregar/Editar"])

    with tab1:
        mostrar_lista_especialidades()
    with tab2:
        gestionar_especialidad()

def mostrar_lista_especialidades():
    especialidades = obtener_especialidades()

    if especialidades:
        st.subheader("Especialidades Registradas")
        for idx, esp in enumerate(especialidades):
            col1, col2, col3, col4 = st.columns([1, 3, 1, 1])
            with col1:
                st.write(f"**ID:** {esp['id']}")
            with col2:
                st.write(f"**{esp['nombre']}**")
            with col3:
                if st.button("✏️", key=f"edit_esp_{esp['id']}", help="Editar"):
                    st.session_state.editando_especialidad = esp
            with col4:
                if st.button("🗑️", key=f"del_esp_{esp['id']}", help="Eliminar"):
                    if eliminar_especialidad(esp['id']):
                        st.success(f"Especialidad '{esp['nombre']}' eliminada")
                        st.rerun()
                    else:
                        st.error("Error al eliminar especialidad")
    else:
        st.info("No hay especialidades registradas")

def gestionar_especialidad():
    editando = "editando_especialidad" in st.session_state

    if editando:
        st.subheader("✏️ Editar Especialidad")
        esp = st.session_state.editando_especialidad
        nombre_inicial = esp['nombre']
        id_esp = esp['id']
    else:
        st.subheader("➕ Agregar Nueva Especialidad")
        nombre_inicial = ""
        id_esp = None

    with st.form("form_especialidad"):
        nombre = st.text_input("Nombre de la Especialidad", value=nombre_inicial)
        col1, col2 = st.columns(2)
        with col1:
            submit = st.form_submit_button("💾 Guardar", use_container_width=True)
        with col2:
            if editando and st.form_submit_button("❌ Cancelar", use_container_width=True):
                del st.session_state.editando_especialidad
                st.rerun()

        if submit and nombre:
            if editando:
                if actualizar_especialidad(id_esp, nombre):
                    st.success(f"Especialidad actualizada: {nombre}")
                    del st.session_state.editando_especialidad
                    st.rerun()
                else:
                    st.error("Error al actualizar especialidad")
            else:
                if agregar_especialidad(nombre):
                    st.success(f"Especialidad agregada: {nombre}")
                    st.rerun()
                else:
                    st.error("Error al agregar especialidad")