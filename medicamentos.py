import streamlit as st
from database_actions import obtener_medicamentos, agregar_medicamento, actualizar_medicamento, eliminar_medicamento
import pandas as pd
from datetime import date, datetime

def mostrar_medicamentos(ver_solo=False):
    st.title("💊 Gestión de Medicamentos")
    st.markdown("---")

    medicamentos = obtener_medicamentos()
    st.subheader("Lista de Medicamentos")

    if medicamentos:
        df = pd.DataFrame(medicamentos)
        # Mostrar todas las columnas relevantes
        columnas = ["id", "nombre", "descripcion", "precio", "stock", "fecha_vencimiento", "laboratorio"]
        columnas_presentes = [col for col in columnas if col in df.columns]
        st.dataframe(df[columnas_presentes], use_container_width=True)
        if not ver_solo:
            for med in medicamentos:
                col1, col2, col3, col4 = st.columns([2, 4, 1, 1])
                with col1:
                    st.write(f"**ID:** {med['id']}")
                with col2:
                    st.write(f"**{med['nombre']}**")
                with col3:
                    if st.button("✏️", key=f"edit_med_{med['id']}", help="Editar"):
                        st.session_state.editando_medicamento = med
                with col4:
                    if st.button("🗑️", key=f"del_med_{med['id']}", help="Eliminar"):
                        if eliminar_medicamento(med['id']):
                            st.success(f"Medicamento '{med['nombre']}' eliminado")
                            st.rerun()
                        else:
                            st.error("Error al eliminar medicamento")
    else:
        st.info("No hay medicamentos registrados")

    if not ver_solo:
        st.subheader("➕ Agregar/Editar Medicamento")
        gestionar_medicamento()

def gestionar_medicamento():
    editando = "editando_medicamento" in st.session_state

    if editando:
        st.subheader("✏️ Editar Medicamento")
        med = st.session_state.editando_medicamento
        nombre_inicial = med['nombre']
        descripcion_inicial = med.get('descripcion', '')
        precio_inicial = med.get('precio', 0.0)
        stock_inicial = med.get('stock', 0)
        laboratorio_inicial = med.get('laboratorio', '')
        # Manejo robusto de la fecha de vencimiento
        fecha_vencimiento_inicial = med.get('fecha_vencimiento', date.today())
        if isinstance(fecha_vencimiento_inicial, str):
            try:
                valor_fecha_venc = date.fromisoformat(fecha_vencimiento_inicial)
            except Exception:
                valor_fecha_venc = date.today()
        elif isinstance(fecha_vencimiento_inicial, datetime):
            valor_fecha_venc = fecha_vencimiento_inicial.date()
        elif isinstance(fecha_vencimiento_inicial, date):
            valor_fecha_venc = fecha_vencimiento_inicial
        else:
            valor_fecha_venc = date.today()
        id_med = med['id']
    else:
        nombre_inicial = ""
        descripcion_inicial = ""
        precio_inicial = 0.0
        stock_inicial = 0
        laboratorio_inicial = ""
        valor_fecha_venc = date.today()
        id_med = None

    with st.form("form_medicamento"):
        nombre = st.text_input("Nombre del Medicamento", value=nombre_inicial)
        descripcion = st.text_area("Descripción", value=descripcion_inicial)
        precio = st.number_input("Precio", min_value=0.0, value=float(precio_inicial), step=0.01, format="%.2f")
        stock = st.number_input("Stock", min_value=0, value=int(stock_inicial), step=1)
        fecha_vencimiento = st.date_input("Fecha de Vencimiento", value=valor_fecha_venc)
        laboratorio = st.text_input("Laboratorio", value=laboratorio_inicial)

        col1, col2 = st.columns(2)
        with col1:
            submit = st.form_submit_button("💾 Guardar", use_container_width=True)
        with col2:
            cancelar = st.form_submit_button("❌ Cancelar", use_container_width=True) if editando else False

        if submit and nombre:
            if editando:
                if actualizar_medicamento(id_med, nombre, descripcion, precio, stock, fecha_vencimiento, laboratorio):
                    st.success(f"Medicamento actualizado: {nombre}")
                    del st.session_state.editando_medicamento
                    st.rerun()
                else:
                    st.error("Error al actualizar medicamento")
            else:
                if agregar_medicamento(nombre, descripcion, precio, stock, fecha_vencimiento, laboratorio):
                    st.success(f"Medicamento agregado: {nombre}")
                    st.rerun()
                else:
                    st.error("Error al agregar medicamento")

        if cancelar:
            if "editando_medicamento" in st.session_state:
                del st.session_state.editando_medicamento
            st.rerun()