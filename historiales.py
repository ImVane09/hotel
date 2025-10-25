import streamlit as st
from database_actions import (
    obtener_historiales_por_paciente,
    agregar_historial,
    obtener_pacientes,
    obtener_doctores,
    obtener_citas,
    obtener_medicamentos,
    obtener_id_paciente_por_usuario  # Debes tener esta función en tu base de datos
)
from datetime import datetime
import pandas as pd

def mostrar_historiales():
    rol = st.session_state.get("rol_usuario", "invitado").lower()
    usuario = st.session_state.get("usuario_actual", "")

    st.title("📜 Historiales Médicos")
    st.markdown("---")

    # Si es paciente/invitado, solo puede ver su propio historial
    if rol in ["invitado", "paciente"]:
        paciente_id = obtener_id_paciente_por_usuario(usuario)
        if not paciente_id:
            st.warning("No se encontró tu información de paciente.")
            return
        mostrar_historial_paciente(paciente_id)
        return

    # Resto de roles: selección de paciente
    pacientes = obtener_pacientes()
    if not pacientes:
        st.warning("No hay pacientes registrados.")
        return

    paciente_options = {p['id']: p['nombre'] for p in pacientes}
    selected_paciente_id = st.selectbox(
        "Seleccione un paciente para ver su historial",
        options=list(paciente_options.keys()),
        format_func=lambda x: paciente_options[x]
    )

    if selected_paciente_id:
        mostrar_historial_paciente(selected_paciente_id)
        mostrar_formulario_nuevo_historial(selected_paciente_id)

def mostrar_historial_paciente(paciente_id):
    st.subheader("Historial del Paciente")
    historiales = obtener_historiales_por_paciente(paciente_id)

    if historiales:
        df = pd.DataFrame([
            {
                "Fecha de Consulta": h['fecha_consulta'],
                "Doctor": h['doctor_nombre'],
                "Diagnóstico": h['diagnostico'],
                "Tratamiento (Medicamentos Recomendados)": h['tratamiento'],
                "Medicamentos Recetados": h['medicamentos'],
                "Observaciones": h['observaciones']
            }
            for h in historiales
        ])
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Este paciente no tiene historial médico registrado.")

def mostrar_formulario_nuevo_historial(paciente_id):
    st.subheader("Agregar Nuevo Registro al Historial")

    doctores = obtener_doctores()
    citas = obtener_citas()
    medicamentos_lista = obtener_medicamentos()

    doctor_options = {d['id']: d['nombre'] for d in doctores}
    cita_options = {c['id']: f"Cita del {c['fecha']} con {c['doctor_nombre']}" for c in citas if c['paciente_id'] == paciente_id}
    medicamento_options = {m['id']: m['nombre'] for m in medicamentos_lista}

    with st.form("form_nuevo_historial"):
        cita_id = st.selectbox(
            "Cita Asociada (opcional)",
            options=[None] + list(cita_options.keys()),
            format_func=lambda x: "Ninguna" if x is None else cita_options[x]
        )
        doctor_id = st.selectbox(
            "Doctor que atendió",
            options=list(doctor_options.keys()),
            format_func=lambda x: doctor_options[x]
        )
        diagnostico = st.text_area("Diagnóstico")
        tratamiento_ids = st.multiselect(
            "Tratamiento (seleccione medicamentos recomendados)",
            options=list(medicamento_options.keys()),
            format_func=lambda x: medicamento_options[x]
        )
        medicamentos_recomendados = ", ".join([medicamento_options[mid] for mid in tratamiento_ids])
        observaciones = st.text_area("Observaciones Adicionales")

        submitted = st.form_submit_button("Guardar Registro")
        if submitted:
            if agregar_historial(
                paciente_id,
                cita_id,
                doctor_id,
                diagnostico,
                medicamentos_recomendados,
                medicamentos_recomendados,
                observaciones
            ):
                st.success("Registro de historial médico guardado exitosamente.")
                st.rerun()
            else:
                st.error("Error al guardar el registro.")