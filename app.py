import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# Configuración de la página
st.set_page_config(page_title="Métricas E-commerce", layout="wide")
BASE_DIR = Path(__file__).resolve().parent
csv_path = BASE_DIR / "data" / "metricas.csv"

# Cargar datos
@st.cache_data
def load_data():
    df = pd.read_csv(csv_path, parse_dates=[
        'order_purchase_timestamp',
        'order_approved_at',
        'order_delivered_carrier_date',
        'order_delivered_customer_date',
        'order_estimated_delivery_date'
    ])
    return df

df = load_data()

# Diccionario de fórmulas - Primera Oleada
formulas = {
    'Ventas_Totales': {
        'calculo': lambda df: df['payment_value'].sum(),
        'descripcion': 'Ventas Totales',
        'formato': '${:,.2f}',
        'icono': '💰'
    },
    'Ventas_Promedio_Mensual': {
        'descripcion': 'Ventas Promedio Mensual',
        'icono': '📆',
        'calculo': lambda df: (
            df
            .groupby(df['order_purchase_timestamp'].dt.to_period('M'))['payment_value']
            .sum()
            .mean()
        ),
        'formato': "${:,.0f}"
    },
    'Ventas_Promedio_Dia': {
        'descripcion': 'Promedio Diaria',
        'icono': '📆',
        'calculo': lambda df: (
            df
            .groupby(df['order_purchase_timestamp'].dt.to_period('D'))['payment_value']
            .sum()
            .mean()
        ),
        'formato': "${:,.0f}"
    },
    'Tiques_Creados': {
        'calculo': lambda df: df['order_id'].nunique(),
        'descripcion': 'Tiques Creados',
        'formato': '{:,}',
        'icono': '🧾'
    },
    'Tiques_en_Proceso': {
        'calculo': lambda df: df[df['order_status'].isin(['processing', 'shipped'])]['order_id'].nunique(),
        'descripcion': 'Tiques en Proceso',
        'formato': '{:,}',
        'icono': '🔄'
    },
    'Tiques_Abiertos': {
        'calculo': lambda df: df[df['order_status'].isin(['created', 'approved', 'invoiced'])]['order_id'].nunique(),
        'descripcion': 'Tiques Abiertos',
        'formato': '{:,}',
        'icono': '📂'
    }
}

# Calcular todas las métricas
metricas = {}
for key, config in formulas.items():
    metricas[key] = config['calculo'](df)

# Título principal
st.title("Dashboard E-commerce - Analisis Tecnico")
st.markdown("### Métricas Clave de Rendimiento")
st.markdown("---")

# Métricas principales en cards
col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.metric(
        label=f"{formulas['Ventas_Totales']['icono']} {formulas['Ventas_Totales']['descripcion']}",
        value=formulas['Ventas_Totales']['formato'].format(metricas['Ventas_Totales'])
    )
with col2:
    st.metric(
        label=f"{formulas['Ventas_Promedio_Mensual']['icono']} {formulas['Ventas_Promedio_Mensual']['descripcion']}",
        value=formulas['Ventas_Promedio_Mensual']['formato'].format(metricas['Ventas_Promedio_Mensual'])
    )


with col3:
    st.metric(
        label=f"{formulas['Ventas_Promedio_Dia']['icono']} {formulas['Ventas_Promedio_Dia']['descripcion']}",
        value=formulas['Ventas_Promedio_Dia']['formato'].format(metricas['Ventas_Promedio_Dia'])
    )

with col4:
    st.metric(
        label=f"{formulas['Tiques_Creados']['icono']} {formulas['Tiques_Creados']['descripcion']}",
        value=formulas['Tiques_Creados']['formato'].format(metricas['Tiques_Creados'])
    )

with col5:
    st.metric(
        label=f"{formulas['Tiques_en_Proceso']['icono']} {formulas['Tiques_en_Proceso']['descripcion']}",
        value=formulas['Tiques_en_Proceso']['formato'].format(metricas['Tiques_en_Proceso'])
    )

with col6:
        st.metric(
        label=f"{formulas['Tiques_Abiertos']['icono']} {formulas['Tiques_Abiertos']['descripcion']}",
        value=formulas['Tiques_Abiertos']['formato'].format(metricas['Tiques_Abiertos'])
    )
    

st.markdown("---")


# Gráficas
tab1, tab2, tab3 = st.tabs(["Evolución de Ventas", "Estados de Órdenes", "Análisis de Entregas"])

with tab1:
    st.subheader("Evolución de Ventas")
    
    # Selector de granularidad temporal (tipo Power BI)
    col_filtro1, col_filtro2 = st.columns([1, 3])
    
    with col_filtro1:
        granularidad = st.selectbox(
            "Selecciona Tiempo de Venta:",
            options=['Diaria', 'Mensual'],
            index=0
        )
    
    # Agrupar según la granularidad seleccionada
    if granularidad == 'Diaria':
        df_ventas = df.groupby(df['order_purchase_timestamp'].dt.date)['payment_value'].sum().reset_index()
        df_ventas.columns = ['Fecha', 'Ventas']
        titulo = 'Ventas Totales por Día'
        promedio = metricas['Ventas_Promedio_Dia']
    else:  # Mensual
        df_ventas = df.groupby(df['order_purchase_timestamp'].dt.to_period('M'))['payment_value'].sum().reset_index()
        df_ventas['order_purchase_timestamp'] = df_ventas['order_purchase_timestamp'].dt.to_timestamp()
        df_ventas.columns = ['Fecha', 'Ventas']
        titulo = 'Ventas Totales por Mes'
        promedio = metricas['Ventas_Promedio_Mensual']
    
    # Gráfica
    fig = px.line(df_ventas, x='Fecha', y='Ventas', title=titulo)
    fig.update_traces(line_color='#1f77b4', line_width=3, mode='lines+markers')
    
    # Agregar línea de promedio
    fig.add_hline(y=promedio, line_dash="dash", line_color="red",
                  annotation_text=f"Promedio: ${promedio:,.0f}",
                  annotation_position="right")
    
    fig.update_layout(
        xaxis_title="Fecha",
        yaxis_title="Ventas ($)",
        hovermode='x unified',
        height=450
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Mostrar métricas debajo de la gráfica
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.metric("💰 Ventas Totales", formulas['Ventas_Totales']['formato'].format(metricas['Ventas_Totales']))
    with col_m2:
        if granularidad == 'Diaria':
            st.metric("📆 Promedio Diario", formulas['Ventas_Promedio_Dia']['formato'].format(promedio))
        else:
            st.metric("📆 Promedio Mensual", formulas['Ventas_Promedio_Mensual']['formato'].format(promedio))
    

with tab2:
    st.subheader("Análisis de Métodos de Pago y Tiempos de Procesamiento")
    
    # Filtro de visualización
    vista = st.radio(
        "Selecciona vista:",
        options=['Métodos de Pago', 'Tiempos de Procesamiento', 'Análisis Completo'],
        horizontal=True
    )
    
    if vista == 'Métodos de Pago':
        # Análisis de métodos de pago
        payment_analysis = df.groupby('payment_type').agg({
            'order_id': 'nunique',
            'payment_value': ['sum', 'mean', 'count']
        }).reset_index()
        payment_analysis.columns = ['Método', 'Órdenes', 'Total_Ventas', 'Ticket_Promedio', 'Transacciones']
        payment_analysis = payment_analysis.sort_values('Total_Ventas', ascending=False)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gráfica de ventas por método
            fig1 = px.bar(payment_analysis, x='Método', y='Total_Ventas',
                         title='Ventas Totales por Método de Pago',
                         text='Total_Ventas',
                         color='Total_Ventas',
                         color_continuous_scale='Viridis')
            fig1.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
            fig1.update_layout(showlegend=False, height=500)
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Gráfica de ticket promedio
            fig2 = px.bar(payment_analysis, x='Método', y='Ticket_Promedio',
                         title='Ticket Promedio por Método',
                         text='Ticket_Promedio',
                         color='Ticket_Promedio',
                         color_continuous_scale='Blues')
            fig2.update_traces(texttemplate='%{text:,.0f}', textposition='outside')
            fig2.update_layout(showlegend=False, height=500)
            st.plotly_chart(fig2, use_container_width=True)
        
        # Tabla resumen
        st.markdown("### Resumen por Método de Pago")
        payment_analysis['Total_Ventas'] = payment_analysis['Total_Ventas'].apply(lambda x: f"${x:,.2f}")
        payment_analysis['Ticket_Promedio'] = payment_analysis['Ticket_Promedio'].apply(lambda x: f"${x:,.2f}")
        st.dataframe(payment_analysis, use_container_width=True, hide_index=True)
    
    elif vista == 'Tiempos de Procesamiento':
        # Calcular tiempo de procesamiento (de compra a aprobación)
        df_tiempo = df[df['order_approved_at'].notna()].copy()
        df_tiempo['tiempo_procesamiento_horas'] = (
            df_tiempo['order_approved_at'] - df_tiempo['order_purchase_timestamp']
        ).dt.total_seconds() / 3600
        
        # Análisis por método de pago
        tiempo_by_payment = df_tiempo.groupby('payment_type').agg({
            'tiempo_procesamiento_horas': ['mean', 'median', 'count'],
            'order_id': 'nunique'
        }).reset_index()
        tiempo_by_payment.columns = ['Método', 'Tiempo_Promedio_Hrs', 'Tiempo_Mediano_Hrs', 'Transacciones', 'Órdenes']
        tiempo_by_payment = tiempo_by_payment.sort_values('Tiempo_Promedio_Hrs')
        
        # Gráfica de tiempos
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name='Tiempo Promedio',
            x=tiempo_by_payment['Método'],
            y=tiempo_by_payment['Tiempo_Promedio_Hrs'],
            marker_color='lightblue',
            text=tiempo_by_payment['Tiempo_Promedio_Hrs'].round(1),
            textposition='outside'
        ))
        fig.add_trace(go.Bar(
            name='Tiempo Mediano',
            x=tiempo_by_payment['Método'],
            y=tiempo_by_payment['Tiempo_Mediano_Hrs'],
            marker_color='darkblue',
            text=tiempo_by_payment['Tiempo_Mediano_Hrs'].round(1),
            textposition='outside'
        ))
        fig.update_layout(
            title='Tiempo de Procesamiento por Método de Pago (Horas)',
            xaxis_title='Método de Pago',
            yaxis_title='Horas',
            barmode='group',
            height=450
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Métricas clave
        col1, col2, col3 = st.columns(3)
        metodo_rapido = tiempo_by_payment.iloc[0]
        metodo_lento = tiempo_by_payment.iloc[-1]
        
        with col1:
            st.metric("Método Más Rápido", 
                     metodo_rapido['Método'],
                     f"{metodo_rapido['Tiempo_Promedio_Hrs']:.1f} hrs")
        with col2:
            st.metric("Método Más Lento", 
                     metodo_lento['Método'],
                     f"{metodo_lento['Tiempo_Promedio_Hrs']:.1f} hrs")
        with col3:
            tiempo_general = df_tiempo['tiempo_procesamiento_horas'].mean()
            st.metric("Promedio General", 
                     f"{tiempo_general:.1f} hrs")
        
        
    else:  # Análisis Completo
        st.markdown("###  Recomendaciones por Método de Pago")
        
        # Combinar análisis
        df_tiempo = df[df['order_approved_at'].notna()].copy()
        df_tiempo['tiempo_procesamiento_horas'] = (
            df_tiempo['order_approved_at'] - df_tiempo['order_purchase_timestamp']
        ).dt.total_seconds() / 3600
        
        analisis_completo = df_tiempo.groupby('payment_type').agg({
            'order_id': 'nunique',
            'payment_value': ['sum', 'mean'],
            'tiempo_procesamiento_horas': 'mean'
        }).reset_index()
        analisis_completo.columns = ['Método', 'Órdenes', 'Total_Ventas', 'Ticket_Promedio', 'Tiempo_Proc_Hrs']
        
        # Calcular score de efectividad
        # Normalizar valores (menor tiempo = mejor, mayor ventas = mejor)
        analisis_completo['Score_Tiempo'] = (
            1 - (analisis_completo['Tiempo_Proc_Hrs'] - analisis_completo['Tiempo_Proc_Hrs'].min()) / 
            (analisis_completo['Tiempo_Proc_Hrs'].max() - analisis_completo['Tiempo_Proc_Hrs'].min())
        ) * 100
        analisis_completo['Score_Ventas'] = (
            (analisis_completo['Total_Ventas'] - analisis_completo['Total_Ventas'].min()) / 
            (analisis_completo['Total_Ventas'].max() - analisis_completo['Total_Ventas'].min())
        ) * 100
        analisis_completo['Score_Efectividad'] = (
            analisis_completo['Score_Tiempo'] * 0.4 + analisis_completo['Score_Ventas'] * 0.6
        )
        analisis_completo = analisis_completo.sort_values('Score_Efectividad', ascending=False)
        
        # Gráfica de efectividad
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=analisis_completo['Tiempo_Proc_Hrs'],
            y=analisis_completo['Total_Ventas'],
            mode='markers+text',
            marker=dict(
                size=analisis_completo['Órdenes'] / 100,
                color=analisis_completo['Score_Efectividad'],
                colorscale='RdYlGn',
                showscale=True,
                colorbar=dict(title="Score<br>Efectividad")
            ),
            text=analisis_completo['Método'],
            textposition='top center',
            hovertemplate='<b>%{text}</b><br>' +
                         'Tiempo: %{x:.1f} hrs<br>' +
                         'Ventas: $%{y:,.0f}<br>' +
                         '<extra></extra>'
        ))
        fig.update_layout(
            title='Efectividad: Tiempo vs Ventas (Tamaño = Volumen de Órdenes)',
            xaxis_title='Tiempo de Procesamiento (Horas)',
            yaxis_title='Ventas Totales ($)',
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Recomendaciones
        st.markdown("###  Recomendaciones")
        
        mejor_metodo = analisis_completo.iloc[0]
        col1, col2 = st.columns(2)
        
        with col1:
            st.success(f"""
            ** Método Más Efectivo: {mejor_metodo['Método']}**
            - Score de Efectividad: {mejor_metodo['Score_Efectividad']:.1f}/100
            - Tiempo de Procesamiento: {mejor_metodo['Tiempo_Proc_Hrs']:.1f} horas
            - Ventas Totales: ${mejor_metodo['Total_Ventas']:,.0f}
            - Ticket Promedio: {mejor_metodo['Ticket_Promedio']:,.2f}
            """)
        
        with col2:
            metodo_rapido = analisis_completo.loc[analisis_completo['Tiempo_Proc_Hrs'].idxmin()]
            st.info(f"""
            ** Método Más Rápido: {metodo_rapido['Método']}**
            - Tiempo de Procesamiento: {metodo_rapido['Tiempo_Proc_Hrs']:.1f} horas
            - Ideal para: Órdenes urgentes o de bajo valor
            - Órdenes Procesadas: {metodo_rapido['Órdenes']:,.0f}
            """)
        
        # Tabla completa
        st.markdown("###  Análisis Detallado")
        display_df = analisis_completo.copy()
        display_df['Total_Ventas'] = display_df['Total_Ventas'].apply(lambda x: f"${x:,.0f}")
        display_df['Ticket_Promedio'] = display_df['Ticket_Promedio'].apply(lambda x: f"${x:,.2f}")
        display_df['Tiempo_Proc_Hrs'] = display_df['Tiempo_Proc_Hrs'].apply(lambda x: f"{x:.1f} hrs")
        display_df['Score_Efectividad'] = display_df['Score_Efectividad'].apply(lambda x: f"{x:.1f}")
        st.dataframe(display_df[['Método', 'Órdenes', 'Total_Ventas', 'Ticket_Promedio', 
                                 'Tiempo_Proc_Hrs', 'Score_Efectividad']], 
                    use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Análisis de Estados de Órdenes")
    
    # Calcular métricas de estados
    tiques_creados = metricas['Tiques_Creados']
    tiques_proceso = metricas['Tiques_en_Proceso']
    tiques_abiertos = metricas['Tiques_Abiertos']
    
    # Métricas en cards superiores
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("🧾 Tiques Creados", formulas['Tiques_Creados']['formato'].format(tiques_creados))
    with col_b:
        st.metric("🔄 Tiques en Proceso", formulas['Tiques_en_Proceso']['formato'].format(tiques_proceso))
    with col_c:
        st.metric("📂 Tiques Abiertos", formulas['Tiques_Abiertos']['formato'].format(tiques_abiertos))
    
    st.markdown("---")
    
    # Selector de tipo de gráfica
    tipo_grafica = st.radio(
        "Selecciona tipo de visualización:",
        options=['Ticket'],
        horizontal=True
    )
    
    # Preparar datos para visualización
    estados_data = pd.DataFrame({
        'Estado': ['Creados', 'Abiertos', 'En Proceso'],
        'Cantidad': [tiques_creados, tiques_abiertos, tiques_proceso],
        'Porcentaje': [
            (tiques_creados / tiques_creados * 100),
            (tiques_abiertos / tiques_creados * 100),
            (tiques_proceso / tiques_creados * 100)
        ]
    })
    
    # Gráficas según selección
    if tipo_grafica == 'Ticket':
        fig = px.bar(estados_data, y='Estado', x='Cantidad',
                     orientation='h',
                     title='Estados de Órdenes',
                     text='Cantidad',
                     color='Cantidad',
                     color_continuous_scale='Blues')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(height=500, showlegend=False)
        
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Tabla de resumen
    st.markdown("### Datos de Estados de Tickes")
    estados_data['Porcentaje'] = estados_data['Porcentaje'].apply(lambda x: f"{x:.1f}%")
    st.dataframe(estados_data, use_container_width=True, hide_index=True)

# Footer
st.markdown("---")
st.caption("Proyecto de Dashboard E-commerce")