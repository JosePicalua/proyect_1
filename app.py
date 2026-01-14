import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# Configuración de la página
st.set_page_config(page_title="Dashboard de Métricas E-commerce", layout="wide")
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
    'Total_Ordenes': {
        'calculo': lambda df: df['order_id'].nunique(),
        'descripcion': 'Total de Órdenes',
        'formato': '{:,}',
        'icono': '📦'
    },
    'AOV': {
        'calculo': lambda df: df['payment_value'].sum() / df['order_id'].nunique(),
        'descripcion': 'Ticket Promedio (AOV)',
        'formato': '${:,.2f}',
        'icono': '🧾'
    },
    'Tasa_Cancelacion': {
        'calculo': lambda df: (df[df['order_status'] == 'cancelled']['order_id'].nunique() / df['order_id'].nunique()) * 100,
        'descripcion': 'Tasa de Cancelación',
        'formato': '{:.2f}%',
        'icono': '❌'
    },
    'Entregas_Tardias': {
        'calculo': lambda df: ((df[df['order_status'] == 'delivered']['order_delivered_customer_date'] > df[df['order_status'] == 'delivered']['order_estimated_delivery_date']).mean()) * 100,
        'descripcion': '% Entregas Tardías',
        'formato': '{:.2f}%',
        'icono': '⏱'
    }
}

# Calcular todas las métricas
metricas = {}
for key, config in formulas.items():
    metricas[key] = config['calculo'](df)

# Título principal
st.title("📊 Dashboard E-commerce - Primera Oleada")
st.markdown("### Métricas Clave de Rendimiento")
st.markdown("---")

# Métricas principales en cards
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        label=f"{formulas['Ventas_Totales']['icono']} {formulas['Ventas_Totales']['descripcion']}",
        value=formulas['Ventas_Totales']['formato'].format(metricas['Ventas_Totales'])
    )

with col2:
    st.metric(
        label=f"{formulas['Total_Ordenes']['icono']} {formulas['Total_Ordenes']['descripcion']}",
        value=formulas['Total_Ordenes']['formato'].format(metricas['Total_Ordenes'])
    )

with col3:
    st.metric(
        label=f"{formulas['AOV']['icono']} {formulas['AOV']['descripcion']}",
        value=formulas['AOV']['formato'].format(metricas['AOV'])
    )

with col4:
    st.metric(
        label=f"{formulas['Tasa_Cancelacion']['icono']} {formulas['Tasa_Cancelacion']['descripcion']}",
        value=formulas['Tasa_Cancelacion']['formato'].format(metricas['Tasa_Cancelacion'])
    )

with col5:
    st.metric(
        label=f"{formulas['Entregas_Tardias']['icono']} {formulas['Entregas_Tardias']['descripcion']}",
        value=formulas['Entregas_Tardias']['formato'].format(metricas['Entregas_Tardias'])
    )

st.markdown("---")


# Gráficas
tab1, tab2, tab3 = st.tabs(["Evolucion en el Timpo", "📊 Estados de Órdenes", "⏰ Análisis de Entregas"])

with tab1:
    st.subheader("Evolución de Ventas Diarias")
    
    # Agrupar por fecha
    df_ventas = df.groupby(df['order_purchase_timestamp'].dt.date)['payment_value'].sum().reset_index()
    df_ventas.columns = ['Fecha', 'Ventas']
    
    fig = px.line(df_ventas, x='Fecha', y='Ventas',
                  title='Ventas Totales por Día')
    fig.update_traces(line_color='#1f77b4', line_width=2)
    fig.update_layout(
        xaxis_title="Fecha",
        yaxis_title="Ventas ($)",
        hovermode='x unified'
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Distribución de Estados de Órdenes")
    
    # Contar estados
    status_counts = df['order_status'].value_counts().reset_index()
    status_counts.columns = ['Estado', 'Cantidad']
    
    fig = px.bar(status_counts, x='Estado', y='Cantidad',
                 title='Cantidad de Órdenes por Estado',
                 color='Cantidad',
                 color_continuous_scale='Blues')
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    
    # Gráfica de pie
    fig_pie = px.pie(status_counts, values='Cantidad', names='Estado',
                     title='Proporción de Estados de Órdenes')
    st.plotly_chart(fig_pie, use_container_width=True)

with tab3:
    st.subheader("Análisis de Tiempos de Entrega")
    
    # Filtrar solo entregas completadas
    delivered = df[df['order_status'] == 'delivered'].copy()
    
    if len(delivered) > 0:
        # Calcular días de diferencia
        delivered['dias_diferencia'] = (
            delivered['order_delivered_customer_date'] - 
            delivered['order_estimated_delivery_date']
        ).dt.days
        
        # Histograma de diferencias
        fig = px.histogram(delivered, x='dias_diferencia',
                          title='Distribución: Días de Adelanto/Retraso en Entregas',
                          labels={'dias_diferencia': 'Días (Negativo=Adelanto, Positivo=Retraso)'},
                          nbins=50)
        fig.update_traces(marker_color='#ff7f0e')
        fig.add_vline(x=0, line_dash="dash", line_color="red", 
                     annotation_text="Entrega a Tiempo")
        st.plotly_chart(fig, use_container_width=True)
        
        # Métricas adicionales
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("🎯 Entregas a Tiempo", 
                     f"{((delivered['dias_diferencia'] <= 0).sum() / len(delivered) * 100):.1f}%")
        with col_b:
            st.metric("⚡ Adelanto Promedio", 
                     f"{delivered[delivered['dias_diferencia'] < 0]['dias_diferencia'].mean():.1f} días")
        with col_c:
            st.metric("🐢 Retraso Promedio", 
                     f"{delivered[delivered['dias_diferencia'] > 0]['dias_diferencia'].mean():.1f} días")
    else:
        st.warning("No hay órdenes entregadas para analizar")

# Footer
st.markdown("---")
st.caption("Dashboard creado con Streamlit 🚀 | Primera Oleada de Métricas")