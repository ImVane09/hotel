import streamlit as st
import pandas as pd
from database import ejecutar_query
from fpdf import FPDF
import tempfile
import os

def exportar_pdf(df, titulo="Reporte"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=titulo, ln=True, align='C')
    pdf.ln(10)
    # Encabezados
    for col in df.columns:
        pdf.cell(40, 10, str(col), 1)
    pdf.ln()
    # Filas
    for _, row in df.iterrows():
        for item in row:
            pdf.cell(40, 10, str(item), 1)
        pdf.ln()
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf.output(temp_file.name)
    return temp_file.name

def mostrar_reportes():
    st.title("📊 Reportes del Sistema")
    st.markdown("---")
    rol = st.session_state.get("rol_usuario", "invitado").lower()

    # Reporte 1: Citas por Doctor (JOIN entre citas, doctores, especialidades)
    st.subheader("Reporte de Citas por Doctor")
    st.markdown(
        "Este reporte muestra la cantidad de citas atendidas por cada doctor, "
        "incluyendo información relevante como especialidad, número de citas completadas, canceladas e ingresos generados."
    )
    reporte_citas_doctor = ejecutar_query("SELECT * FROM vista_citas_doctor", fetch=True)
    if reporte_citas_doctor:
        df_citas_doctor = pd.DataFrame(reporte_citas_doctor)
        st.dataframe(df_citas_doctor)
        if st.button("Exportar a PDF - Citas por Doctor"):
            pdf_path = exportar_pdf(df_citas_doctor, "Reporte de Citas por Doctor")
            with open(pdf_path, "rb") as f:
                st.download_button("Descargar PDF", f, file_name="reporte_citas_doctor.pdf")
            os.remove(pdf_path)
    else:
        st.info("No hay datos para el reporte de citas por doctor.")

    st.markdown("---")

    # Reporte 2: Pacientes Activos (JOIN entre pacientes y citas)
    st.subheader("Reporte de Pacientes Activos")
    st.markdown(
        "Este reporte muestra los pacientes que han tenido al menos una cita, "
        "su edad, género, seguro médico, total de citas y la fecha de su última cita."
    )
    reporte_pacientes_activos = ejecutar_query("SELECT * FROM vista_pacientes_activos", fetch=True)
    if reporte_pacientes_activos:
        df_pacientes_activos = pd.DataFrame(reporte_pacientes_activos)
        st.dataframe(df_pacientes_activos)
        if st.button("Exportar a PDF - Pacientes Activos"):
            pdf_path = exportar_pdf(df_pacientes_activos, "Reporte de Pacientes Activos")
            with open(pdf_path, "rb") as f:
                st.download_button("Descargar PDF", f, file_name="reporte_pacientes_activos.pdf")
            os.remove(pdf_path)
    else:
        st.info("No hay datos para el reporte de pacientes activos.")

    st.markdown("---")

    # Reporte 3: Inventario Crítico de Medicamentos
    st.subheader("Inventario Crítico de Medicamentos")
    st.markdown(
        "Este reporte muestra los medicamentos cuyo stock es igual o menor a 20 unidades, "
        "lo que permite identificar necesidades de reposición y evitar desabasto."
    )
    query_inventario_critico = """
    SELECT nombre, descripcion, stock, fecha_vencimiento, laboratorio
    FROM medicamentos
    WHERE stock <= 20
    ORDER BY stock ASC
    """
    reporte_inventario_critico = ejecutar_query(query_inventario_critico, fetch=True)
    if reporte_inventario_critico:
        df_inventario_critico = pd.DataFrame(reporte_inventario_critico)
        st.dataframe(df_inventario_critico)
        if st.button("Exportar a PDF - Inventario Crítico"):
            pdf_path = exportar_pdf(df_inventario_critico, "Inventario Crítico de Medicamentos")
            with open(pdf_path, "rb") as f:
                st.download_button("Descargar PDF", f, file_name="reporte_inventario_critico.pdf")
            os.remove(pdf_path)
    else:
        st.info("No hay medicamentos con inventario crítico.")

    st.markdown("---")

    # Reporte 4: Usuarios del Sistema por Rol (solo para administrador)
    if rol == "administrador":
        st.subheader("Usuarios del Sistema por Rol")
        st.markdown(
            "Este reporte muestra los usuarios registrados en el sistema agrupados por su rol, "
            "permitiendo visualizar la distribución de roles y el acceso al sistema."
        )
        query_usuarios_roles = """
        SELECT u.username, u.nombre_completo, r.nombre AS rol, u.email, u.activo, u.ultimo_acceso
        FROM usuarios u
        JOIN roles r ON u.rol_id = r.id
        ORDER BY r.nombre, u.username
        """
        reporte_usuarios_roles = ejecutar_query(query_usuarios_roles, fetch=True)
        if reporte_usuarios_roles:
            df_usuarios_roles = pd.DataFrame(reporte_usuarios_roles)
            st.dataframe(df_usuarios_roles)
            if st.button("Exportar a PDF - Usuarios por Rol"):
                pdf_path = exportar_pdf(df_usuarios_roles, "Usuarios del Sistema por Rol")
                with open(pdf_path, "rb") as f:
                    st.download_button("Descargar PDF", f, file_name="reporte_usuarios_roles.pdf")
                os.remove(pdf_path)
        else:
            st.info("No hay usuarios registrados en el sistema.")