import streamlit as st
from datetime import datetime
import pandas as pd
from database_actions import (
    obtener_citas,
    agregar_cita,
    actualizar_cita,
    eliminar_cita,
    obtener_pacientes,
    obtener_doctores,
    obtener_id_paciente_por_usuario
)

def mostrar_citas():
    rol = st.session_state.get("rol_usuario", "invitado").lower()
    usuario = st.session_state.get("usuario_actual", "")
    st.title("📅 Gestión de Citas Médicas")
    st.markdown("---")

    pacientes = obtener_pacientes()
    doctores = obtener_doctores()

    if not pacientes or not doctores:
        st.warning("⚠️ Necesita tener pacientes y doctores registrados para crear citas")
        return

    # Si es paciente/invitado, solo puede ver, agendar y modificar sus propias citas
    if rol in ["invitado", "paciente"]:
        paciente_id = obtener_id_paciente_por_usuario(usuario)
        if not paciente_id:
            st.warning("No se encontró tu información de paciente.")
            return

        # Mostrar solo las citas del paciente actual
        citas = [c for c in obtener_citas() if c['paciente_id'] == paciente_id]
        fecha_actual = datetime.now()

        st.subheader("Mis Citas")
        if citas:
            df = pd.DataFrame([
                {
                    "ID": c['id'],
                    "Doctor": c['doctor_nombre'],
                    "Especialidad": c['especialidad_nombre'],
                    "Fecha": datetime.fromisoformat(str(c['fecha'])).strftime("%d/%m/%Y"),
                    "Hora": datetime.fromisoformat(str(c['fecha'])).strftime("%H:%M"),
                    "Motivo": c['motivo'][:50] + "..." if c['motivo'] and len(c['motivo']) > 50 else (c['motivo'] or ""),
                    "Estado": "Pasada" if datetime.fromisoformat(str(c['fecha'])) < fecha_actual else "Pendiente"
                }
                for c in citas
            ])
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No tienes citas registradas.")

        st.markdown("---")
        with st.expander("➕ Agendar nueva cita"):
            agregar_cita_paciente(paciente_id, doctores)

        # SOLO MODIFICAR (NO ELIMINAR) SUS CITAS
        st.markdown("---")
        with st.expander("✏️ Editar una de mis citas"):
            ids = [c['id'] for c in citas]
            if ids:
                cita_sel = st.selectbox("Seleccione la cita a editar (ID)", options=ids, key="editar_cita_id_paciente")
                cita = next((c for c in citas if c['id'] == cita_sel), None)
                if cita:
                    nuevo_motivo = st.text_area("📝 Motivo de la consulta", value=cita['motivo'])
                    if st.button("Guardar cambios", key="btn_guardar_edicion_paciente"):
                        if actualizar_cita(cita_sel, cita['paciente_id'], cita['doctor_id'], cita['fecha'], nuevo_motivo):
                            st.success("Cita actualizada exitosamente")
                            st.rerun()
                        else:
                            st.error("Error al actualizar la cita")
            else:
                st.info("No hay citas para editar.")
        return

    # --- Resto de roles (admin, medico, recepcionista) ---
    st.subheader("🔍 Filtros de búsqueda")
    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])

    with col1:
        filtro_fecha = st.date_input("📅 Filtrar por fecha (opcional)", value=None)

    with col2:
        nombres_pacientes = ["Todos"] + sorted(list(set([c['paciente_nombre'] for c in obtener_citas()])))
        filtro_paciente = st.selectbox("👤 Filtrar por paciente", options=nombres_pacientes)

    with col3:
        nombres_doctores = ["Todos"] + sorted(list(set([c['doctor_nombre'] for c in obtener_citas()])))
        filtro_doctor = st.selectbox("👨‍⚕️ Filtrar por doctor", options=nombres_doctores)

    with col4:
        mostrar_pasadas = st.checkbox("Mostrar citas pasadas", value=False)

    citas = obtener_citas()
    fecha_actual = datetime.now()

    citas_filtradas = []
    for c in citas:
        fecha_cita = datetime.fromisoformat(str(c['fecha']))
        if filtro_fecha and fecha_cita.date() != filtro_fecha:
            continue
        if filtro_paciente != "Todos" and c['paciente_nombre'] != filtro_paciente:
            continue
        if filtro_doctor != "Todos" and c['doctor_nombre'] != filtro_doctor:
            continue
        if not mostrar_pasadas and fecha_cita < fecha_actual:
            continue
        citas_filtradas.append(c)

    if not citas_filtradas:
        mensaje = "No hay citas que coincidan con los filtros seleccionados"
        if filtro_paciente != "Todos" or filtro_doctor != "Todos" or filtro_fecha:
            mensaje += f"\n- Paciente: {filtro_paciente}"
            mensaje += f"\n- Doctor: {filtro_doctor}"
            mensaje += f"\n- Fecha: {filtro_fecha or 'Sin filtrar'}"
        st.info(mensaje)
    else:
        df = pd.DataFrame([
            {
                "ID": c['id'],
                "Paciente": c['paciente_nombre'],
                "Doctor": c['doctor_nombre'],
                "Especialidad": c['especialidad_nombre'],
                "Fecha": datetime.fromisoformat(str(c['fecha'])).strftime("%d/%m/%Y"),
                "Hora": datetime.fromisoformat(str(c['fecha'])).strftime("%H:%M"),
                "Motivo": c['motivo'][:50] + "..." if c['motivo'] and len(c['motivo']) > 50 else (c['motivo'] or ""),
                "Estado": "Pasada" if datetime.fromisoformat(str(c['fecha'])) < fecha_actual else "Pendiente"
            }
            for c in citas_filtradas
        ])
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📊 Total de citas", len(citas_filtradas))
        with col2:
            pendientes = len([c for c in citas_filtradas if datetime.fromisoformat(str(c['fecha'])) >= fecha_actual])
            st.metric("⏳ Citas pendientes", pendientes)
        with col3:
            pasadas = len(citas_filtradas) - pendientes
            st.metric("✅ Citas pasadas", pasadas)
        st.dataframe(df, use_container_width=True)

    st.markdown("---")

    # --- ELIMINAR CITA ---
    with st.expander("🗑️ Eliminar una cita"):
        ids = [c['id'] for c in citas_filtradas]
        if ids:
            cita_sel = st.selectbox("Seleccione la cita a eliminar (ID)", options=ids, key="eliminar_cita_id")
            if st.button("Eliminar cita seleccionada", key="btn_eliminar_cita", use_container_width=True):
                if eliminar_cita(cita_sel):
                    st.success("Cita eliminada exitosamente")
                    st.rerun()
                else:
                    st.error("Error al eliminar la cita")
        else:
            st.info("No hay citas para eliminar con los filtros actuales")

    if "edit_cita_id" not in st.session_state:
        st.session_state.edit_cita_id = None

    with st.expander("✏️ Editar una cita existente"):
        ids = [c['id'] for c in citas_filtradas]
        if ids:
            cita_sel = st.selectbox("Seleccione la cita a editar (ID)", options=ids)
            if st.button("Cargar datos para editar"):
                st.session_state.edit_cita_id = cita_sel
                st.rerun()
        else:
            st.info("No hay citas para editar con los filtros actuales")

    if st.session_state.edit_cita_id:
        cita = next((c for c in citas if c['id'] == st.session_state.edit_cita_id), None)
        if cita:
            st.markdown("---")
            st.subheader(f"✏️ Editando cita ID {cita['id']}")
            agregar_o_editar_cita(pacientes, doctores, cita, key_suffix="edit")
            if st.button("Cancelar edición"):
                st.session_state.edit_cita_id = None
                st.rerun()
        else:
            st.error("Cita seleccionada no encontrada")
            st.session_state.edit_cita_id = None
    else:
        with st.expander("➕ Agregar nueva cita"):
            agregar_o_editar_cita(pacientes, doctores, None, key_suffix="new")

def agregar_cita_paciente(paciente_id, doctores):
    from datetime import date, time
    doc_opciones = {d['id']: f"{d['nombre']} - {d['especialidad_nombre'] or 'Sin especialidad'}" for d in doctores}
    with st.form("form_cita_paciente"):
        doctor_id = st.selectbox(
            "👨‍⚕️ Doctor",
            options=list(doc_opciones.keys()),
            format_func=lambda x: doc_opciones[x]
        )
        fecha_cita = st.date_input("📅 Fecha", value=date.today())
        hora_cita = st.time_input("🕐 Hora", value=datetime.now().time())
        motivo = st.text_area("📝 Motivo de la consulta")
        submit = st.form_submit_button("Agendar cita")
        if submit:
            fecha_completa = datetime.combine(fecha_cita, hora_cita)
            exito = agregar_cita(paciente_id, doctor_id, fecha_completa, motivo)
            if exito:
                st.success("Cita agregada exitosamente")
                st.rerun()
            else:
                st.error("Error al agregar cita")

def agregar_o_editar_cita(pacientes, doctores, cita, key_suffix=""):
    paciente_id_init = cita['paciente_id'] if cita else pacientes[0]['id']
    doctor_id_init = cita['doctor_id'] if cita else doctores[0]['id']
    fecha_init = datetime.fromisoformat(str(cita['fecha'])) if cita else datetime.now()
    motivo_init = cita['motivo'] if cita else ""

    pac_opciones = {p['id']: p['nombre'] for p in pacientes}
    doc_opciones = {d['id']: f"{d['nombre']} - {d['especialidad_nombre'] or 'Sin especialidad'}" for d in doctores}

    form_key = f"form_cita_{key_suffix}"
    with st.form(form_key):
        paciente_id = st.selectbox(
            "👤 Paciente",
            options=list(pac_opciones.keys()),
            format_func=lambda x: pac_opciones[x],
            index=list(pac_opciones.keys()).index(paciente_id_init) if paciente_id_init in pac_opciones else 0
        )
        doctor_id = st.selectbox(
            "👨‍⚕️ Doctor",
            options=list(doc_opciones.keys()),
            format_func=lambda x: doc_opciones[x],
            index=list(doc_opciones.keys()).index(doctor_id_init) if doctor_id_init in doc_opciones else 0
        )
        fecha_cita = st.date_input("📅 Fecha", value=fecha_init.date())
        hora_cita = st.time_input("🕐 Hora", value=fecha_init.time())
        motivo = st.text_area("📝 Motivo de la consulta", value=motivo_init)

        submit_text = "Actualizar cita" if cita else "Agregar cita"
        submit = st.form_submit_button(submit_text)

        if submit:
            fecha_completa = datetime.combine(fecha_cita, hora_cita)
            if cita:
                exito = actualizar_cita(cita['id'], paciente_id, doctor_id, fecha_completa, motivo)
                if exito:
                    st.success("Cita actualizada exitosamente")
                    st.session_state.edit_cita_id = None
                    st.rerun()
                else:
                    st.error("Error al actualizar cita")
            else:
                exito = agregar_cita(paciente_id, doctor_id, fecha_completa, motivo)
                if exito:
                    st.success("Cita agregada exitosamente")
                    st.rerun()
                else:
                    st.error("Error al agregar cita")