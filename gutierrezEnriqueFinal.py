import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

ventas_final=pd.read_excel("ventas1.xlsx")
marketing_final=pd.read_csv("marketing.csv")
clientes_final=pd.read_csv("clientes.csv")
empleados_final=pd.read_csv("data_empleados.csv")

#print(ventas_final.isnull().shape.sum())
#print(marketing_final.isnull().shape.sum())
#print(clientes_final.isnull().shape.sum())
#print(empleados_final.isnull().shape.sum())

ventas_final.columns = (
    ventas_final.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

for col in ['sede','producto']:
    ventas_final[col]= ventas_final[col].astype(str).str.strip().str.lower()

ventas_limpia_final=(
    ventas_final['ventas']
    .astype(str)
    .str.replace('$','',regex=False)
    .str.strip()
)
ventas_final['ventas']=np.round(pd.to_numeric(ventas_limpia_final, errors='coerce'),2)

meses_map={
    'enero':1,'febrero':2,'marzo':3, 'abril':4,
    'mayo':5, 'junio':5, 'julio':7, 'agosto':8,
    'septiembre':9, 'octubre':10, 'noviembre':11,'diciembre':12
}
ventas_final['mes']=ventas_final['mes'].astype(str).str.strip().str.lower()
ventas_final['mes_num']=ventas_final['mes'].map(meses_map)

for col in ['producto', 'canal']:
    marketing_final[col]=(
        marketing_final[col]
        .astype(str)
        .str.strip()
        .str.lower()
        .str.normalize('NFKD').str.encode('ascii',errors='ignore').str.decode('utf-8')  
    )
marketing_final['id_campanha']=pd.to_numeric(marketing_final['id_campanha'], errors='coerce')
marketing_final['costo']=np.round(pd.to_numeric(marketing_final['costo'], errors='coerce'),2)

for col_fecha in ['fecha_inicio','fecha_fin']:
    marketing_final[col_fecha]=pd.to_datetime(marketing_final[col_fecha],dayfirst=True, errors='coerce')

for col_fecha in ['fecha_inicio', 'fecha_fin']:
    marketing_final['duracion_dias']=(marketing_final['fecha_fin'] - marketing_final['fecha_inicio']).dt.days
    marketing_final['mes_inicio_num']=marketing_final['fecha_inicio'].dt.month

for col in ['nombre', 'ciudad']:
    clientes_final[col]=(
        clientes_final[col]
        .astype(str)
        .str.strip()
        .str.lower()
        .str.normalize('NFKD').str.encode('ascii', errors='ignore').str.decode('utf-8') 
    )

clientes_final['id_cliente']=pd.to_numeric(clientes_final['id_cliente'],errors='coerce')
clientes_final['edad']=pd.to_numeric(clientes_final['edad'], errors='coerce')
clientes_final['ingresos']=np.round(pd.to_numeric(clientes_final['ingresos'],errors='coerce'),2)

empleados_final.columns=(
    empleados_final.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
    .str.normalize('NFKD').str.encode('ascii', errors='ignore').str.decode('utf-8')
)
empleados_final['id']=pd.to_numeric(empleados_final['id'], errors='coerce')

for col in ['nombre','email','estudios']:
    empleados_final[col]=(
        empleados_final[col]
        .astype(str)
        .str.strip()
        .str.lower()
        .str.normalize('NFKD').str.encode('ascii', errors='ignore').str.decode('utf-8')
    )
tiene_arroba= empleados_final['email'].str.contains('@', regex=False, na=False)
empleados_final['email']=np.where(tiene_arroba, empleados_final['email'],np.nan)

empleados_final['telefono']=(
    empleados_final['telefono']
    .astype(str)
    .str.strip()
    .str.replace('-', '',regex=False)
)

#_____________ETAPA 2____________________

ventas_mensuales=(
    ventas_final
    .groupby(['mes_num','mes'], as_index=False)['ventas']
    .sum()
    .sort_values('mes_num')
)
ventas_mensuales['ventas']=np.round(ventas_mensuales['ventas'], 2)
ventas_mensuales['mes_etiqueta']= ventas_mensuales['mes'].str.capitalize()

#_____________GRAFICOS_____________________________

plt.figure(figsize=(10,5))
sns.barplot(
    data=ventas_mensuales,
    x='mes_etiqueta',
    y='ventas',
    hue='mes_etiqueta',
    palette='viridis'
)
plt.title('Total de ventas mensuales', fontsize=14, fontweight='bold')
plt.xlabel('Mes', fontsize=12)
plt.ylabel('Ventas ($)', fontsize=12)
plt.xticks(rotation=45)

plt.ticklabel_format(style='plain', axis='y')
plt.tight_layout()
#plt.show()

ventas_productos=(
    ventas_final
    .groupby('producto',as_index=False)['ventas']
    .sum()
    .sort_values(by='ventas', ascending=False)
)
umbral_rendimiento=np.mean(ventas_productos['ventas'])
productos_top=ventas_productos[ventas_productos['ventas']>umbral_rendimiento].copy()
ventas_alto_rendimiento=ventas_final[ventas_final['producto'].isin(productos_top['producto'])].copy()

#print(f"Promedio de ventas por productos: ${umbral_rendimiento:,.2f}")
#print("\n--- PRODUCTOS DE ALTO RENDIMIENTO ---")
#print(productos_top)

total_ingresos_top=np.sum(productos_top['ventas'])
productos_top['porcentaje_ingreso']=np.round((productos_top['ventas']/ total_ingresos_top)* 100, 2)

#________Graficos_________________________

fig, axes =plt.subplots(1, 2, figsize=(16, 6))
sns.barplot(
    data=productos_top,
    x='ventas',
    y='producto',
    hue='producto',
    palette='magma',
    legend=False,
    ax=axes[0]
)
axes[0].set_title('Ingresos Totales: Productos de Alto Rendimiento', fontsize=13, fontweight='bold')
axes[0].set_xlabel('Ingresos Generados ($)', fontsize=11)
axes[0].set_ylabel('Producto', fontsize=11)
axes[0].ticklabel_format(style='plain', axis='x')

matriz_sede_producto=ventas_alto_rendimiento.pivot_table(
    index='producto',
    columns='sede',
    values='ventas',
    aggfunc='sum'
)

sns.heatmap(
    matriz_sede_producto,
    annot=True,
    fmt=',.0f',
    cmap='YlOrRd',
    linewidths=1.5,
    linecolor='black',
    ax=axes[1]
)
axes[1].set_title('Mapa de Calor: Ingresos por Producto Top y Sede', fontsize=13, fontweight='bold')
axes[1].set_xlabel('Sede', fontsize=11)
axes[1].set_ylabel('Producto', fontsize=11)

plt.tight_layout()
#plt.show()

resumen_ventas = (
    ventas_final
    .groupby('producto', as_index=False)
    .agg(
        ventas_totales=('ventas', 'sum'),
        cantidad_ventas=('ventas', 'count')
    )
)

resumen_marketing = (
    marketing_final
    .groupby('producto', as_index=False)
    .agg(
        costo_marketing=('costo', 'sum'),
        cantidad_campanhas=('id_campanha', 'count')
    )
)

#_______________Combinar tablas________________________

ventas_vs_mkt = pd.merge(
    resumen_ventas,
    resumen_marketing,
    on='producto',
    how='outer'
)
ventas_vs_mkt['ventas_totales'] = ventas_vs_mkt['ventas_totales'].fillna(0)
ventas_vs_mkt['costo_marketing'] = ventas_vs_mkt['costo_marketing'].fillna(0)

ventas_vs_mkt['ventas_por_peso_invertido'] = np.where(
    ventas_vs_mkt['costo_marketing'] > 0,
    np.round(ventas_vs_mkt['ventas_totales'] / ventas_vs_mkt['costo_marketing'], 2),
    0
)

#print("--- TABLA COMBINADA: VENTAS VS MARKETING POR PRODUCTO ---")
#print(ventas_vs_mkt.sort_values(by='ventas_totales', ascending=False))
# ==============================================================================
# BLOQUE A: GRÁFICO DE DISPERSIÓN Y REGRESIÓN (VENTAS VS MARKETING)
# ==============================================================================
# Limpiamos posibles nulos y ordenamos por eje X para distribuir bien las etiquetas
ventas_vs_mkt = (
    ventas_vs_mkt
    .dropna(subset=['costo_marketing', 'ventas_totales', 'producto'])
    .sort_values(by='costo_marketing')
    .reset_index(drop=True)
)

plt.figure(figsize=(14, 8))

sns.regplot(
    data=ventas_vs_mkt,
    x='costo_marketing',
    y='ventas_totales',
    scatter_kws={'s': 95, 'color': '#1f77b4', 'alpha': 0.85},
    line_kws={'color': '#d62728', 'linewidth': 2}
)

# Alternamos posiciones en los 4 cuadrantes alrededor de cada punto (dx, dy)
desplazamientos = [
    (8, 12),     # Derecha - Arriba
    (-8, -16),   # Izquierda - Abajo
    (8, 26),     # Derecha - Más arriba
    (-8, -28)    # Izquierda - Más abajo
]

for i, fila in ventas_vs_mkt.iterrows():
    dx, dy = desplazamientos[i % len(desplazamientos)]
    etiqueta = str(fila['producto']).capitalize()
    # Si dx es positivo, el texto nace hacia la derecha ('left'); si es negativo, hacia la izquierda ('right')
    alineacion = 'left' if dx > 0 else 'right'
    
    plt.annotate(
        etiqueta,
        xy=(fila['costo_marketing'], fila['ventas_totales']),
        xytext=(dx, dy),
        textcoords='offset points',
        ha=alineacion,
        fontsize=9,
        fontweight='medium',
        color='black',
        arrowprops=dict(arrowstyle='-', color='gray', lw=0.7, alpha=0.75)
    )

plt.margins(x=0.18, y=0.18)
plt.title('Relación entre Inversión en Marketing y Ventas Totales por Producto', fontsize=14, fontweight='bold')
plt.xlabel('Costo Total de Marketing ($)', fontsize=11)
plt.ylabel('Ventas Totales ($)', fontsize=11)
plt.ticklabel_format(style='plain', axis='y')
plt.grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()
plt.show() # <-- Descomentado para que esta ventana se muestre completa antes de pasar al EDA


# ==============================================================================
# BLOQUE B: ESTADÍSTICA DESCRIPTIVA (TENDENCIA CENTRAL Y DISPERSIÓN)
# ==============================================================================
serie_ventas = pd.to_numeric(ventas_final['ventas'], errors='coerce').dropna()

media = np.mean(serie_ventas)                 
mediana = np.median(serie_ventas)            
moda = serie_ventas.mode().iloc[0]   

desvio_estandar = np.std(serie_ventas, ddof=1)  
varianza = np.var(serie_ventas, ddof=1)        
minimo = np.min(serie_ventas)                   
maximo = np.max(serie_ventas)                   
rango = maximo - minimo 

q1 = np.percentile(serie_ventas, 25)           
q3 = np.percentile(serie_ventas, 75)           
iqr = q3 - q1   

coef_variacion = (desvio_estandar / media) * 100

print("=" * 65)
print("INFORME DE ESTADÍSTICA DESCRIPTIVA - VENTAS PROCESADAS")
print("=" * 65)
print(f"Total de operaciones analizadas : {len(serie_ventas)}")
print("-" * 65)
print("1. MEDIDAS DE TENDENCIA CENTRAL:")
print(f"   • Media (Promedio)           : ${media:,.2f}")
print(f"   • Mediana (Percentil 50)     : ${mediana:,.2f}")
print(f"   • Moda (Más frecuente)       : ${moda:,.2f}")
print("-" * 65)
print("2. MEDIDAS DE DISPERSIÓN Y POSICIÓN:")
print(f"   • Venta Mínima               : ${minimo:,.2f}")
print(f"   • Venta Máxima               : ${maximo:,.2f}")
print(f"   • Rango Total (Máx - Mín)    : ${rango:,.2f}")
print(f"   • Desvío Estándar            : ${desvio_estandar:,.2f}")
print(f"   • Varianza                   : {varianza:,.2f}")
print(f"   • Cuartil 1 (Q1 - 25%)       : ${q1:,.2f}")
print(f"   • Cuartil 3 (Q3 - 75%)       : ${q3:,.2f}")
print(f"   • Rango Intercuartílico (IQR): ${iqr:,.2f}")
print(f"   • Coeficiente de Variación   : {coef_variacion:.2f}%")
print("=" * 65)


# ==============================================================================
# BLOQUE C: ANÁLISIS EXPLORATORIO VISUAL (EDA - TABLERO 2x2 COMPLETO)
# ==============================================================================
ventas_ord = ventas_final.dropna(subset=['ventas', 'mes_num']).sort_values('mes_num').copy()
ventas_ord['mes_etiqueta'] = ventas_ord['mes'].str.capitalize()

fig, axes = plt.subplots(2, 2, figsize=(16, 11))

# 1. Arriba Izquierda: Histograma + Curva de Densidad (KDE)
sns.histplot(
    data=ventas_ord,
    x='ventas',
    bins=20,
    kde=True,
    color='#2b5c8f',
    ax=axes[0, 0]
)
axes[0, 0].ticklabel_format(style='plain', axis='x')
axes[0, 0].axvline(media, color='red', linestyle='--', linewidth=2, label=f'Media: ${media:,.0f}')
axes[0, 0].axvline(mediana, color='green', linestyle='-', linewidth=2, label=f'Mediana: ${mediana:,.0f}')
axes[0, 0].set_title('Distribución de Montos de Venta (Histograma + KDE)', fontsize=12, fontweight='bold')
axes[0, 0].set_xlabel('Monto de Venta ($)')
axes[0, 0].set_ylabel('Frecuencia (Cantidad de Operaciones)')
axes[0, 0].legend()

# 2. Arriba Derecha: Diagrama de Caja (Boxplot) por Sede
sns.boxplot(
    data=ventas_ord,
    x='sede',
    y='ventas',
    hue='sede',
    palette='Set2',
    legend=False,
    ax=axes[0, 1]
)
axes[0, 1].set_title('Dispersión y Valores Atípicos de Ventas por Sede (Boxplot)', fontsize=12, fontweight='bold')
axes[0, 1].set_xlabel('Sede')
axes[0, 1].set_ylabel('Ventas ($)')
axes[0, 1].ticklabel_format(style='plain', axis='y')

# 3. Abajo Izquierda: Tendencia Mensual por Sede (Línea con Puntos y Sombra)
# (Este es el gráfico que faltaba y dejaba este cuadrante en blanco)
sns.lineplot(
    data=ventas_ord,
    x='mes_etiqueta',
    y='ventas',
    hue='sede',
    marker='o',
    errorbar=('ci', 95),
    ax=axes[1, 0]
)
axes[1, 0].set_title('Evolución Mensual del Ticket Promedio por Sede', fontsize=12, fontweight='bold')
axes[1, 0].set_xlabel('Mes')
axes[1, 0].set_ylabel('Ventas Promedio ($)')
axes[1, 0].tick_params(axis='x', rotation=45)
axes[1, 0].ticklabel_format(style='plain', axis='y')
axes[1, 0].grid(True, linestyle='--', alpha=0.4)

# 4. Abajo Derecha: Mapa de Calor (Sede vs Mes)
tabla_calor_eda = ventas_ord.pivot_table(
    index='sede',
    columns='mes_num',
    values='ventas',
    aggfunc='sum'
)
nombres_meses = ventas_ord.drop_duplicates('mes_num').sort_values('mes_num')['mes_etiqueta']
tabla_calor_eda.columns = nombres_meses

sns.heatmap(
    tabla_calor_eda,
    annot=True,
    fmt=',.0f',
    cmap='YlOrRd',
    linewidths=1,
    linecolor='white',
    ax=axes[1, 1]
)
axes[1, 1].set_title('Mapa de Calor: Estacionalidad de Ventas (Sede vs. Mes)', fontsize=12, fontweight='bold')
axes[1, 1].set_xlabel('Mes')
axes[1, 1].set_ylabel('Sede')

plt.tight_layout()
plt.show()

# ==============================================================================
# PUNTO 3 DEL CARTÓN 3: ANÁLISIS DE CORRELACIÓN (MATEMÁTICO Y VISUAL)
# ==============================================================================
# Sumamos la duración promedio de campañas por producto desde marketing_final
duracion_mkt = (
    marketing_final
    .groupby('producto', as_index=False)['duracion_dias']
    .mean()
    .rename(columns={'duracion_dias': 'duracion_promedio_dias'})
)

# Unimos esa métrica a nuestra tabla combinada 'ventas_vs_mkt'
df_correlacion = pd.merge(ventas_vs_mkt, duracion_mkt, on='producto', how='left').fillna(0)

# Seleccionamos solo las columnas numéricas relevantes para medir correlación
cols_numericas = [
    'ventas_totales',
    'cantidad_ventas',
    'costo_marketing',
    'cantidad_campanhas',
    'duracion_promedio_dias'
]

# Calculamos la Matriz de Correlación de Pearson (valores entre -1 y +1)
matriz_corr = df_correlacion[cols_numericas].corr()

print("\n" + "=" * 65)
print("INFORME DE CORRELACIÓN DE PEARSON (ENTRE -1 Y +1)")
print("=" * 65)
print(np.round(matriz_corr, 3))
print("=" * 65)

# Visualización doble: Matriz de Calor de Correlación + Dispersión (Volumen vs Ingresos)
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Gráfico 3A: Mapa de Calor de Correlación
sns.heatmap(
    matriz_corr,
    annot=True,
    fmt='.2f',              # 2 decimales (ej: 0.85)
    cmap='coolwarm',        # Azul = correlación negativa, Rojo = correlación positiva
    vmin=-1, vmax=1,        # Escala fija estándar de correlación (-1 a 1)
    linewidths=1.5,
    linecolor='white',
    ax=axes[0]
)
axes[0].set_title('Matriz de Correlación entre Variables Clave', fontsize=12, fontweight='bold')
axes[0].tick_params(axis='x', rotation=30)

# Gráfico 3B: Dispersión entre Cantidad de Operaciones y Ventas Totales
r_vol_ventas = matriz_corr.loc['cantidad_ventas', 'ventas_totales']
sns.regplot(
    data=df_correlacion,
    x='cantidad_ventas',
    y='ventas_totales',
    scatter_kws={'s': 90, 'color': '#2ca02c', 'alpha': 0.85},
    line_kws={'color': '#111111', 'linewidth': 2},
    ax=axes[1]
)
axes[1].set_title(f'Correlación: Cantidad de Ventas vs. Ingresos (r = {r_vol_ventas:.2f})', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Cantidad de Operaciones Realizadas')
axes[1].set_ylabel('Ventas Totales ($)')
axes[1].ticklabel_format(style='plain', axis='y')
axes[1].grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()
plt.show()


# ==============================================================================
# PUNTO 4 DEL CARTÓN 3: CONSOLIDACIÓN FINAL DE DATOS PARA PRESENTACIÓN
# ==============================================================================
# 1. Detectamos cuál fue la sede líder (mayor facturación) para cada producto
ventas_sede_prod = (
    ventas_final
    .groupby(['producto', 'sede'], as_index=False)['ventas']
    .sum()
    .sort_values('ventas', ascending=False)
)
sede_lider_por_producto = (
    ventas_sede_prod
    .drop_duplicates(subset=['producto'])[['producto', 'sede', 'ventas']]
    .rename(columns={'sede': 'sede_lider', 'ventas': 'ventas_sede_lider'})
)

# 2. Unimos todo en la Tabla Maestra Consolidada
df_consolidado_final = pd.merge(
    df_correlacion,
    sede_lider_por_producto,
    on='producto',
    how='left'
)

# 3. Agregamos indicadores ejecutivos clave para la presentación
total_general_ventas = np.sum(df_consolidado_final['ventas_totales'])
promedio_ventas_prod = np.mean(df_consolidado_final['ventas_totales'])

df_consolidado_final['participacion_ingresos_%'] = np.round(
    (df_consolidado_final['ventas_totales'] / total_general_ventas) * 100, 2
)
df_consolidado_final['ticket_promedio'] = np.where(
    df_consolidado_final['cantidad_ventas'] > 0,
    np.round(df_consolidado_final['ventas_totales'] / df_consolidado_final['cantidad_ventas'], 2),
    0
)
df_consolidado_final['categoria_rendimiento'] = np.where(
    df_consolidado_final['ventas_totales'] > promedio_ventas_prod,
    'Alto Rendimiento',
    'Rendimiento Estándar'
)

# Ordenamos de mayor a menor facturación y redondeamos valores monetarios
df_consolidado_final = df_consolidado_final.sort_values(by='ventas_totales', ascending=False).reset_index(drop=True)
df_consolidado_final['ventas_totales'] = np.round(df_consolidado_final['ventas_totales'], 2)
df_consolidado_final['costo_marketing'] = np.round(df_consolidado_final['costo_marketing'], 2)
df_consolidado_final['duracion_promedio_dias'] = np.round(df_consolidado_final['duracion_promedio_dias'], 1)

print("\n" + "=" * 80)
print("TABLA CONSOLIDADA FINAL - HALLAZGOS CLAVE POR PRODUCTO")
print("=" * 80)
print(df_consolidado_final.to_string(index=False))
print("=" * 80)

# 4. Exportamos el dataset consolidado listo para usar en el Cartón 4 (Presentación)
df_consolidado_final.to_csv("datos_consolidados_final.csv", index=False, encoding='utf-8-sig')
print("[OK] Archivo 'datos_consolidados_final.csv' exportado correctamente.")

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)
fechas = pd.date_range(start='2025-01-01', periods=24, freq='ME')
df = pd.DataFrame({
    'Fecha': fechas,
    'Mes': fechas.strftime('%Y-%m'),
    'Trimestre': fechas.to_period('Q').astype(str),
    'Categoria': np.random.choice(['Electrónica', 'Hogar', 'Indumentaria', 'Deportes'], 24),
    'Ventas': np.random.randint(15000, 65000, 24),
    'Unidades': np.random.randint(100, 800, 24),
    'Costo_Marketing': np.random.randint(1500, 9000, 24)
})

colores_mpl = ['blue', 'gold', 'red', 'violet']

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

axes[0].plot(df['Mes'], df['Ventas'], color='blue', marker='o', linewidth=2)
axes[0].set_title('Tendencia Mensual de Ventas')
axes[0].set_xlabel('Período')
axes[0].set_ylabel('Ventas ($)')
axes[0].tick_params(axis='x', rotation=90)
axes[0].grid(True, linestyle='--', alpha=0.5)

ventas_trimestre = df.groupby('Trimestre')['Ventas'].sum().head(4)
axes[1].bar(ventas_trimestre.index, ventas_trimestre.values, color=colores_mpl)
axes[1].set_title('Ventas Totales por Trimestre')
axes[1].set_xlabel('Trimestre')
axes[1].set_ylabel('Ventas ($)')

categorias = df['Categoria'].unique()
for i, cat in enumerate(categorias):
    subset = df[df['Categoria'] == cat]
    axes[2].scatter(subset['Costo_Marketing'], subset['Ventas'], color=colores_mpl[i], label=cat, s=80, alpha=0.85)

axes[2].set_title('Ventas vs Inversión en Marketing')
axes[2].set_xlabel('Costo Marketing ($)')
axes[2].set_ylabel('Ventas ($)')
axes[2].legend()

plt.tight_layout()
plt.show()

import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style='whitegrid', context='notebook')
paleta_sb = ['#8A2BE2', '#FFD700', '#800020', '#FF69B4']

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

sns.boxplot(
    data=df,
    x='Categoria',
    y='Ventas',
    hue='Categoria',
    palette=paleta_sb,
    legend=False,
    ax=axes[0]
)
axes[0].set_title('Distribución de Ventas por Categoría')
axes[0].set_xlabel('Categoría')
axes[0].set_ylabel('Ventas ($)')

sns.violinplot(
    data=df,
    x='Categoria',
    y='Unidades',
    hue='Categoria',
    palette=paleta_sb,
    legend=False,
    inner='quartile',
    ax=axes[1]
)
axes[1].set_title('Densidad de Unidades Vendidas')
axes[1].set_xlabel('Categoría')
axes[1].set_ylabel('Unidades')

sns.regplot(
    data=df,
    x='Costo_Marketing',
    y='Ventas',
    scatter_kws={'color': '#800020', 's': 60, 'alpha': 0.7},
    line_kws={'color': '#8A2BE2', 'linewidth': 2},
    ax=axes[2]
)
axes[2].set_title('Regresión: Marketing vs Ventas')
axes[2].set_xlabel('Costo Marketing ($)')
axes[2].set_ylabel('Ventas ($)')

plt.tight_layout()
plt.show()

import plotly.graph_objects as go
from plotly.subplots import make_subplots

paleta_plotly = ['#8A2BE2', '#FFD700', '#800020', '#FF69B4']

fig = make_subplots(
    rows=2,
    cols=2,
    subplot_titles=(
        'Evolución Temporal de Ventas',
        'Participación por Categoría',
        'Relación Marketing vs Ventas',
        'Unidades Vendidas por Trimestre'
    ),
    specs=[
        [{'type': 'xy'}, {'type': 'domain'}],
        [{'type': 'xy'}, {'type': 'xy'}]
    ]
)

fig.add_trace(
    go.Scatter(
        x=df['Fecha'],
        y=df['Ventas'],
        mode='lines+markers',
        name='Ventas Mensuales',
        line=dict(color='#8A2BE2', width=3)
    ),
    row=1, col=1
)

ventas_cat = df.groupby('Categoria')['Ventas'].sum().reset_index()
fig.add_trace(
    go.Pie(
        labels=ventas_cat['Categoria'],
        values=ventas_cat['Ventas'],
        marker=dict(colors=paleta_plotly),
        hole=0.4,
        name='Categorías'
    ),
    row=1, col=2
)

for i, cat in enumerate(df['Categoria'].unique()):
    sub = df[df['Categoria'] == cat]
    fig.add_trace(
        go.Scatter(
            x=sub['Costo_Marketing'],
            y=sub['Ventas'],
            mode='markers',
            name=cat,
            marker=dict(color=paleta_plotly[i], size=10)
        ),
        row=2, col=1
    )

unidades_trim = df.groupby('Trimestre')['Unidades'].sum().reset_index()
fig.add_trace(
    go.Bar(
        x=unidades_trim['Trimestre'],
        y=unidades_trim['Unidades'],
        marker_color='#800020',
        name='Unidades Trimestrales'
    ),
    row=2, col=2
)

fig.update_layout(
    title_text='Dashboard Interactivo de Ventas - SynthData',
    height=750,
    template='plotly_white',
    hovermode='closest'
)

fig.update_xaxes(rangeslider_visible=True, row=1, col=1)
fig.show()


#print("n---Particpacion de ingresos (solo top)---")
#print(productos_top)
#print("---------VENTAS MENSUALES________")
#print(ventas_mensuales[['mes_etiqueta', 'ventas']])
#print(ventas_final.head())
#print(marketing_final.head())
#print(clientes_final.head())
#print(empleados_final.head(5))
#print(empleados_final.columns)