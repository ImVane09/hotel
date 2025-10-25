import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from database_actions import obtener_estadisticas, obtener_citas, obtener_especialidades, obtener_doctores
from datetime import datetime, timedelta

def mostrar_dashboard():
    st.title(" Sistema Médico")
    st.markdown("---")
    
  
    stats = obtener_estadisticas()
    
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="👥 Total Pacientes",
            value=stats['total_pacientes'],
            delta=None
        )
    
    with col2:
        st.metric(
            label="👨‍⚕️ Total Doctores",
            value=stats['total_doctores'],
            delta=None
        )
    
    with col3:
        st.metric(
            label="🩺 Especialidades",
            value=stats['total_especialidades'],
            delta=None
        )
    
    with col4:
        st.metric(
            label="📅 Citas Próximas",
            value=stats['citas_proximas'],
            delta=None
        )
    
    st.markdown("---")
    
   
    col1, col2 = st.columns(2)
    
    with col1:
        mostrar_grafico_citas_mes()
    
    with col2:
        mostrar_grafico_especialidades()
    
    
    st.markdown("---")
    mostrar_proximas_citas()

def mostrar_grafico_citas_mes():
    st.subheader("📈 Citas por Mes")
    citas = obtener_citas()
    
    if citas:
    
        meses = {}
        for cita in citas:
            fecha = datetime.fromisoformat(str(cita['fecha']))
            mes_key = fecha.strftime('%Y-%m')
            mes_nombre = fecha.strftime('%B %Y')
            meses[mes_key] = meses.get(mes_key, {'nombre': mes_nombre, 'count': 0})
            meses[mes_key]['count'] += 1
        
        if meses:
           
            fig = px.bar(
                x=[v['nombre'] for v in meses.values()],
                y=[v['count'] for v in meses.values()],
                title="Citas por Mes"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos de citas para mostrar")
    else:
        st.info("No hay citas registradas")

def mostrar_grafico_especialidades():
    st.subheader("🩺 Doctores por Especialidad")
    especialidades = obtener_especialidades()
    
    if especialidades:
        
        doctores = obtener_doctores()
        
        esp_count = {}
        for esp in especialidades:
            esp_count[esp['nombre']] = sum(1 for doc in doctores if doc['especialidad_id'] == esp['id'])
        
        if any(esp_count.values()):
            fig = px.pie(
                values=list(esp_count.values()),
                names=list(esp_count.keys()),
                title="Distribución de Doctores por Especialidad"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay doctores asignados a especialidades")
    else:
        st.info("No hay especialidades registradas")

def mostrar_proximas_citas():
    st.subheader("📅 Próximas Citas (7 días)")
    citas = obtener_citas()
    
    if citas:
       
        fecha_actual = datetime.now()
        fecha_limite = fecha_actual + timedelta(days=7)
        
        citas_proximas = []
        for cita in citas:
            fecha_cita = datetime.fromisoformat(str(cita['fecha']))
            if fecha_actual <= fecha_cita <= fecha_limite:
                citas_proximas.append(cita)
        
        if citas_proximas:
          
            citas_proximas.sort(key=lambda x: x['fecha'])
            
            for cita in citas_proximas[:5]:  
                fecha_cita = datetime.fromisoformat(str(cita['fecha']))
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    st.write(f"**👤 {cita['paciente_nombre']}**")
                    st.write(f"👨‍⚕️ {cita['doctor_nombre']}")
                
                with col2:
                    st.write(f"📅 {fecha_cita.strftime('%d/%m/%Y')}")
                    st.write(f"🕐 {fecha_cita.strftime('%H:%M')}")
                
                with col3:
                    st.write(f"🩺 {cita['especialidad_nombre']}")
                
                st.markdown("---")
        else:
            st.info("No hay citas programadas para los próximos 7 días")
    else:
        st.info("No hay citas registradas")