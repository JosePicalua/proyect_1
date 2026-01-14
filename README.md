# 📊 Dashboard de Métricas E-commerce

Dashboard interactivo desarrollado con **Streamlit** para análisis de métricas clave de un negocio de e-commerce. Permite visualizar ventas, órdenes, métodos de pago y tiempos de entrega de forma dinámica e intuitiva.

## 🎯 ¿Para qué se utiliza?

Este dashboard permite:
- **Monitorear ventas** en tiempo real con granularidad diaria y mensual
- **Analizar métodos de pago** y su efectividad (tiempo de procesamiento vs ventas)
- **Evaluar estados de órdenes** mediante múltiples tipos de visualización
- **Identificar entregas tardías** y patrones de tiempo de entrega
- **Tomar decisiones basadas en datos** con métricas clave del negocio

## 🛠️ Tecnologías Utilizadas

- **Python 3.x**
- **Streamlit** - Framework para aplicaciones web interactivas
- **Pandas** - Manipulación y análisis de datos
- **Plotly** - Visualizaciones interactivas (gráficas de línea, barras, embudo, sunburst, box plots)

## 📦 Instalación
```bash
# Clonar el repositorio
git clone https://github.com/tu-usuario/tu-repo.git
cd tu-repo

# Instalar dependencias
pip install -r requirements.txt
```

## 🚀 Cómo Ejecutar
```bash
streamlit run app.py
```

El dashboard se abrirá automáticamente en tu navegador en `http://localhost:8501`

## 📂 Estructura de Datos

El dashboard espera un archivo CSV (`data/metricas.csv`) con las siguientes columnas:
- `order_id` - ID único de la orden
- `order_status` - Estado de la orden (delivered, cancelled, processing, etc.)
- `order_purchase_timestamp` - Fecha de compra
- `order_approved_at` - Fecha de aprobación
- `order_delivered_carrier_date` - Fecha de entrega a carrier
- `order_delivered_customer_date` - Fecha de entrega al cliente
- `order_estimated_delivery_date` - Fecha estimada de entrega
- `payment_value` - Valor del pago
- `payment_type` - Tipo de pago (credit_card, boleto, etc.)

## 🎨 Características

### 📈 Tab 1: Evolución de Ventas
- **Filtro de granularidad**: Selecciona entre vista diaria o mensual
- **Línea de promedio**: Visualiza el promedio de ventas según granularidad
- **Métricas dinámicas**: Ventas totales, promedio del período y total de períodos

### 💳 Tab 2: Análisis de Métodos de Pago
Tres vistas diferentes:
- **Métodos de Pago**: Ventas totales y ticket promedio por método
- **Tiempos de Procesamiento**: Análisis de velocidad de procesamiento por método
- **Análisis Completo**: Score de efectividad combinando tiempo y ventas con recomendaciones

### 📦 Tab 3: Estados de Órdenes
- **Selector de visualización**: Elige entre Funnel, Barras, Donut o Sunburst
- **Métricas de tiques**: Creados, en proceso y abiertos
- **Tabla resumen**: Desglose detallado de estados

## 🎮 Cómo Interactuar

1. **Selecciona granularidad temporal** en el Tab 1 para ver ventas diarias o mensuales
2. **Cambia entre vistas** en el Tab 2 para analizar métodos de pago desde diferentes perspectivas
3. **Prueba diferentes tipos de gráficas** en el Tab 3 para visualizar estados de órdenes
4. **Revisa el sidebar** para ver las fórmulas utilizadas en cada métrica
5. **Expande "Ver datos originales"** para inspeccionar el dataset raw

## 📊 Métricas Calculadas

- **Ventas Totales** (`payment_value.sum()`)
- **Total de Órdenes** (`order_id.nunique()`)
- **AOV** (Ticket Promedio): `ventas_totales / total_ordenes`
- **Tasa de Cancelación**: `(cancelled / total) * 100`
- **% Entregas Tardías**: `(entregadas_tarde / total_entregadas) * 100`
- **Ventas Promedio Mensual/Diaria**: Promedio agrupado por período
- **Score de Efectividad**: `(Score_Tiempo * 0.4) + (Score_Ventas * 0.6)`

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT.

## 👤 Autor

ANTONNY JOSE PICALUA FLOREZ - ANALISTA DE DATOS - https://github.com/JosePicalua/proyect_1

---

⭐ Si te gustó este proyecto, dale una estrella en GitHub!