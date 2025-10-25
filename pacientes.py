import streamlit as st
from database_actions import obtener_pacientes, agregar_paciente, actualizar_paciente, eliminar_paciente
from datetime import date, datetime

def recargar():
    try:
        st.experimental_rerun()
    except AttributeError:
        st.session_state['dummy'] = st.session_state.get('dummy', 0) + 1

def calcular_edad(fecha_nacimiento):
    if not fecha_nacimiento:
        return ""
    if isinstance(fecha_nacimiento, str):
        try:
            nacimiento = date.fromisoformat(fecha_nacimiento)
        except Exception:
            return ""
    elif isinstance(fecha_nacimiento, datetime):
        nacimiento = fecha_nacimiento.date()
    elif isinstance(fecha_nacimiento, date):
        nacimiento = fecha_nacimiento
    else:
        return ""
    hoy = date.today()
    return hoy.year - nacimiento.year - ((hoy.month, hoy.day) < (nacimiento.month, nacimiento.day))

def mostrar_pacientes():
    st.title("📋 Gestión de Pacientes")
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["📋 Lista de Pacientes", "➕ Agregar Nuevo Paciente"])
    
    with tab1:
        mostrar_lista_pacientes()
    
    with tab2:
        gestionar_paciente()

def mostrar_lista_pacientes():
    pacientes = obtener_pacientes()
    
    if not pacientes:
        st.info("No hay pacientes registrados")
        return
    
    st.subheader("Pacientes Registrados")
    buscar = st.text_input("🔍 Buscar paciente por nombre", "")
    
    if buscar:
        pacientes = [p for p in pacientes if buscar.lower() in (p['nombre'] + " " + p['apellidos']).lower()]
    
    if not pacientes:
        st.info("No se encontraron pacientes con ese criterio")
        return
    
    for paciente in pacientes:
        with st.container():
            col1, col2, col3, col4 = st.columns([1, 4, 1, 1])
            with col1:
                st.write(f"**ID:** {paciente['id']}")
            with col2:
                st.write(f"**👤 {paciente['nombre']} {paciente['apellidos']}**")
                if paciente.get('fecha_nacimiento'):
                    st.write(f"🎂 Fecha de nacimiento: {paciente['fecha_nacimiento']}")
                    edad = calcular_edad(paciente['fecha_nacimiento'])
                    if edad != "":
                        st.write(f"🎈 Edad: {edad} años")
                if paciente.get('genero'):
                    st.write(f"⚧️ Género: {paciente['genero']}")
                if paciente.get('seguro_medico'):
                    st.write(f"🩺 Seguro médico: {paciente['seguro_medico']}")
                if paciente.get('telefono'):
                    st.write(f"📞 {paciente['telefono']}")
                if paciente.get('contacto'):
                    st.write(f"📧 {paciente['contacto']}")
                if paciente.get('direccion'):
                    st.write(f"🏠 {paciente['direccion']}")
            with col3:
                if st.button("✏️", key=f"edit_pac_{paciente['id']}", help="Editar paciente"):
                    st.session_state['editando_paciente'] = paciente
                    recargar()
            with col4:
                if st.button("🗑️", key=f"del_pac_{paciente['id']}", help="Eliminar paciente"):
                    if eliminar_paciente(paciente['id']):
                        st.success(f"Paciente '{paciente['nombre']} {paciente['apellidos']}' eliminado")
                        recargar()
                    else:
                        st.error("Error al eliminar paciente")
            
            # Si estamos editando este paciente, mostramos el formulario de edición inline
            if 'editando_paciente' in st.session_state and st.session_state['editando_paciente']['id'] == paciente['id']:
                mostrar_formulario_edicion(paciente)
            
            st.markdown("---")

def mostrar_formulario_edicion(paciente):
    # Manejo robusto de la fecha
    fecha_valor = paciente.get('fecha_nacimiento')
    if isinstance(fecha_valor, str):
        try:
            valor_fecha = date.fromisoformat(fecha_valor)
        except Exception:
            valor_fecha = date.today()
    elif isinstance(fecha_valor, datetime):
        valor_fecha = fecha_valor.date()
    elif isinstance(fecha_valor, date):
        valor_fecha = fecha_valor
    else:
        valor_fecha = date.today()

    with st.form(f"form_editar_paciente_{paciente['id']}"):
        nombre = st.text_input("👤 Nombre", value=paciente['nombre'])
        apellidos = st.text_input("👤 Apellidos", value=paciente['apellidos'])
        fecha_nacimiento = st.date_input(
            "🎂 Fecha de nacimiento",
            value=valor_fecha,
            min_value=date(1900, 1, 1),
            max_value=date.today()
        )
        genero = st.selectbox("⚧️ Género", options=["M", "F", "Otro"], index=["M", "F", "Otro"].index(paciente.get('genero', "Otro")))
        contacto = st.text_input("📧 Email/Contacto", value=paciente.get('contacto', ''))
        telefono = st.text_input("📞 Teléfono", value=paciente.get('telefono', ''), max_chars=20)
        direccion = st.text_area("🏠 Dirección", value=paciente.get('direccion', ''))
        seguro_medico = st.text_input("🩺 Seguro médico", value=paciente.get('seguro_medico', ''))
        edad = calcular_edad(fecha_nacimiento)
        st.info(f"Edad calculada: {edad} años")
        
        col1, col2 = st.columns(2)
        with col1:
            submit = st.form_submit_button("💾 Guardar Cambios")
        with col2:
            cancelar = st.form_submit_button("❌ Cancelar Edición")
        
        if submit:
            pacientes = obtener_pacientes()
            existe = any(
                (p['nombre'].strip().lower() + " " + p['apellidos'].strip().lower()) == (nombre.strip().lower() + " " + apellidos.strip().lower()) and p['id'] != paciente['id']
                for p in pacientes
            )
            if existe:
                st.error("Ya existe un paciente con ese nombre.")
                return
            
            if actualizar_paciente(paciente['id'], nombre, apellidos, contacto, telefono, direccion, fecha_nacimiento, genero, seguro_medico):
                st.success(f"Paciente actualizado: {nombre} {apellidos}")
                del st.session_state['editando_paciente']
                recargar()
            else:
                st.error("Error al actualizar paciente")
        
        if cancelar:
            del st.session_state['editando_paciente']
            recargar()

def gestionar_paciente():
    editando = "editando_paciente" in st.session_state
    
    if editando:
        pac = st.session_state['editando_paciente']
        st.subheader("✏️ Editar Paciente")
        # Manejo robusto de la fecha
        fecha_valor = pac.get('fecha_nacimiento')
        if isinstance(fecha_valor, str):
            try:
                fecha_nacimiento_inicial = date.fromisoformat(fecha_valor)
            except Exception:
                fecha_nacimiento_inicial = date.today()
        elif isinstance(fecha_valor, datetime):
            fecha_nacimiento_inicial = fecha_valor.date()
        elif isinstance(fecha_valor, date):
            fecha_nacimiento_inicial = fecha_valor
        else:
            fecha_nacimiento_inicial = date.today()
        nombre_inicial = pac['nombre']
        apellidos_inicial = pac['apellidos']
        genero_inicial = pac.get('genero', "Otro")
        contacto_inicial = pac.get('contacto', '')
        telefono_inicial = pac.get('telefono', '')
        direccion_inicial = pac.get('direccion', '')
        seguro_medico_inicial = pac.get('seguro_medico', '')
        id_pac = pac['id']
    else:
        st.subheader("➕ Agregar Nuevo Paciente")
        nombre_inicial = ""
        apellidos_inicial = ""
        fecha_nacimiento_inicial = date.today()
        genero_inicial = "Otro"
        contacto_inicial = ""
        telefono_inicial = ""
        direccion_inicial = ""
        seguro_medico_inicial = ""
        id_pac = None
    
    with st.form("form_paciente"):
        nombre = st.text_input("👤 Nombre", value=nombre_inicial)
        apellidos = st.text_input("👤 Apellidos", value=apellidos_inicial)
        fecha_nacimiento = st.date_input(
            "🎂 Fecha de nacimiento",
            value=fecha_nacimiento_inicial,
            min_value=date(1900, 1, 1),
            max_value=date.today()
        )
        genero = st.selectbox("⚧️ Género", options=["M", "F", "Otro"], index=["M", "F", "Otro"].index(genero_inicial))
        contacto = st.text_input("📧 Email/Contacto", value=contacto_inicial)
        telefono = st.text_input("📞 Teléfono", value=telefono_inicial, max_chars=20)
        direccion = st.text_area("🏠 Dirección", value=direccion_inicial)
        seguro_medico = st.text_input("🩺 Seguro médico", value=seguro_medico_inicial)
        edad = calcular_edad(fecha_nacimiento)
        st.info(f"Edad calculada: {edad} años")
        
        col1, col2 = st.columns(2)
        with col1:
            submit = st.form_submit_button("💾 Guardar")
        with col2:
            if editando:
                cancelar = st.form_submit_button("❌ Cancelar")
            else:
                cancelar = False
        
        if submit and nombre:
            pacientes = obtener_pacientes()
            existe = any(
                (p['nombre'].strip().lower() + " " + p['apellidos'].strip().lower()) == (nombre.strip().lower() + " " + apellidos.strip().lower()) and (id_pac is None or p['id'] != id_pac)
                for p in pacientes
            )
            if existe:
                st.error("Ya existe un paciente con ese nombre.")
                return
            
            if editando:
                if actualizar_paciente(id_pac, nombre, apellidos, contacto, telefono, direccion, fecha_nacimiento, genero, seguro_medico):
                    st.success(f"Paciente actualizado: {nombre} {apellidos}")
                    del st.session_state['editando_paciente']
                    recargar()
                else:
                    st.error("Error al actualizar paciente")
            else:
                if agregar_paciente(nombre, apellidos, contacto, telefono, direccion, fecha_nacimiento, genero, seguro_medico):
                    st.success(f"Paciente agregado: {nombre} {apellidos}")
                    recargar()
                else:
                    st.error("Error al agregar paciente")
        
        if cancelar:
            if 'editando_paciente' in st.session_state:
                del st.session_state['editando_paciente']
            recargar()

if __name__ == "__main__":
    mostrar_pacientes()