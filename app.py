import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from folium.plugins import HeatMap
import plotly.express as px
import plotly.graph_objects as go
from optimizer import solve_facility_location

st.set_page_config(page_title="ERP Logístico & Financeiro", page_icon="📈", layout="wide", initial_sidebar_state="collapsed")

# CSS Avançado (Dark Mode / Corporate BI)
st.markdown("""
<style>
    .main { background-color: #0d1117; }
    h1, h2, h3, h4, p, span { color: #e6edf3; }
    
    /* Estilo das Abas (Tabs) */
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] { height: 60px; white-space: pre-wrap; font-size: 18px; font-weight: 600;}
    
    /* Estilo dos Cartões de KPI */
    .metric-card {
        background: linear-gradient(145deg, #161b22, #1c2128);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        border: 1px solid #30363d;
        text-align: center;
        margin-bottom: 20px;
    }
    .metric-value { font-size: 32px; font-weight: bold; color: #58a6ff; margin: 10px 0; }
    .metric-label { font-size: 14px; color: #8b949e; text-transform: uppercase; letter-spacing: 1px; }
    
    /* Ajuste de espaçamento do Header Global */
    div[data-testid="column"] { align-items: center; display: flex; }
    
    /* Reduzir espaços mortos (Top Padding) */
    .block-container { padding-top: 1rem !important; padding-bottom: 1rem !important; }
    header { visibility: hidden; } /* Esconde a barra nativa do Streamlit */
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    df_dcs = pd.read_csv("dcs.csv")
    df_cust = pd.read_csv("customers.csv")
    df_dist = pd.read_csv("distances.csv")
    df_fin = pd.read_csv("financials.csv")
    return df_dcs, df_cust, df_dist, df_fin

df_dcs, df_cust, df_dist, df_fin = load_data()

# ==========================================
# HEADER GLOBAL (Filtros e Logo)
# ==========================================
col_title, col_filters, col_img = st.columns([2, 6, 2])

with col_title:
    st.markdown("<h2 style='margin-bottom:0px; margin-top:10px;'><span style='color: #00FFFF;'>AS</span> <span style='color: #FF00FF;'>Logística</span></h2>", unsafe_allow_html=True)
    st.markdown("<span style='color:#8b949e; font-size: 14px;'>Dashboard Executivo Integrado</span>", unsafe_allow_html=True)

with col_filters:
    f1, f2, f3 = st.columns(3)
    global_ano = f1.selectbox("Ano", ["Todos"] + list(df_fin['ano'].unique()))
    global_mes = f2.selectbox("Mês", ["Todos"] + list(df_fin['mes_nome'].unique()))
    global_fornecedor = f3.selectbox("Fornecedor", ["Todos"] + list(df_fin['fornecedor'].unique()))

with col_img:
    try:
        st.image("assets/logo_carreta.png", use_container_width=True)
    except:
        pass

st.markdown("<style> div.stTabs { margin-top: -60px; } </style>", unsafe_allow_html=True)

# ==========================================
# APLICAÇÃO DOS FILTROS GLOBAIS NO FINANCEIRO
# ==========================================
df_fin_filtered = df_fin.copy()
if global_ano != "Todos":
    df_fin_filtered = df_fin_filtered[df_fin_filtered['ano'] == global_ano]
if global_mes != "Todos":
    df_fin_filtered = df_fin_filtered[df_fin_filtered['mes_nome'] == global_mes]
if global_fornecedor != "Todos":
    df_fin_filtered = df_fin_filtered[df_fin_filtered['fornecedor'] == global_fornecedor]

# ==========================================
# ESTRUTURA DE ABAS
# ==========================================
tab1, tab2, tab3 = st.tabs(["🗺️ Otimização de Malha", "📈 Análise de Vendas & Margem", "⚖️ Fluxo de Caixa (DRE)"])

# ==========================================
# ABA 1: MALHA LOGÍSTICA
# ==========================================
with tab1:
    col_cfg1, col_cfg2 = st.columns([1, 2])
    with col_cfg1:
        max_dcs = st.slider("Máximo de CDs Abertos", 1, len(df_dcs), 6)
    with col_cfg2:
        cenario_log = st.selectbox("Cenário de Demanda", ["Base", "Alta Temporada (+20%)", "Crise (-15%)"])

    df_cust_scenario = df_cust.copy()
    if cenario_log == "Alta Temporada (+20%)":
        df_cust_scenario['demand'] = (df_cust_scenario['demand'] * 1.2).astype(int)
    elif cenario_log == "Crise (-15%)":
        df_cust_scenario['demand'] = (df_cust_scenario['demand'] * 0.85).astype(int)

    with st.spinner('Otimizando malha...'):
        df_assign, opened_dcs, total_cost, status = solve_facility_location(df_cust_scenario, df_dcs, df_dist, max_dcs=max_dcs)

    if status == 'Optimal':
        col_map, col_tables = st.columns([2, 1])
        
        with col_map:
            df_plot = df_assign.merge(df_cust_scenario[['customer_id', 'state', 'lat', 'lon']], on='customer_id', how='left')
            df_plot = df_plot.rename(columns={'lat': 'cust_lat', 'lon': 'cust_lon', 'state': 'cust_state'})
            df_plot = df_plot.merge(df_dcs[['dc_id', 'lat', 'lon', 'city']], on='dc_id', how='left')
            df_plot = df_plot.rename(columns={'lat': 'dc_lat', 'lon': 'dc_lon', 'city': 'dc_city'})
            
            m = folium.Map(location=[-15.0, -50.0], zoom_start=4, tiles="cartodbdark_matter")
            heat_data = [[row['cust_lat'], row['cust_lon'], row['demand']] for _, row in df_plot.iterrows()]
            HeatMap(heat_data, radius=25, blur=20, max_zoom=1, gradient={0.4: 'blue', 0.65: 'lime', 1: 'red'}).add_to(m)

            for _, row in df_plot.iterrows():
                folium.PolyLine(
                    locations=[[row['dc_lat'], row['dc_lon']], [row['cust_lat'], row['cust_lon']]],
                    color='#FF00FF', weight=1, opacity=0.3,
                    tooltip=f"{row['cust_state']} &rarr; CD {row['dc_city']} | {row['demand']} pedidos"
                ).add_to(m)

            for _, row in df_plot.iterrows():
                folium.CircleMarker(
                    location=[row['cust_lat'], row['cust_lon']],
                    radius=3, color='#00FFFF', fill=True, fill_opacity=0.8,
                    tooltip=f"Estado: {row['cust_state']} | Demanda: {row['demand']} pedidos"
                ).add_to(m)

            opened_dc_data = df_dcs[df_dcs['dc_id'].isin(opened_dcs)]
            for _, row in opened_dc_data.iterrows():
                folium.CircleMarker(
                    location=[row['lat'], row['lon']],
                    radius=7, color='#FFA500', fill=True, fill_opacity=1.0,
                    tooltip=f"CD: {row['city']}"
                ).add_to(m)

            st_folium(m, width=1200, height=600, use_container_width=True, returned_objects=[])

        with col_tables:
            st.markdown("##### 🏆 Custos de Operação")
            st.info(f"Custo Logístico Total: **R$ {total_cost:,.0f}**".replace(",", "."))
            st.success(f"Distância Média de Entrega: **{df_assign['distance_km'].mean():.0f} km**")
            
            st.markdown("##### 📋 Alocação de Clientes (CD)")
            summary = df_plot.groupby(['cust_state', 'dc_city'])['demand'].sum().reset_index()
            summary = summary.rename(columns={'cust_state': 'Estado', 'dc_city': 'Atendido por', 'demand': 'Pedidos'})
            st.dataframe(summary.sort_values('Pedidos', ascending=False), height=250, hide_index=True, use_container_width=True)

# ==========================================
# ABA 2: VENDAS E MARGEM (Dashboard Power BI)
# ==========================================
with tab2:
    # KPIs Estilo Power BI usando os dados globais filtrados
    total_rev = df_fin_filtered['receita'].sum()
    total_lucro = df_fin_filtered['lucro_operacional'].sum()
    margem_pct = (total_lucro / total_rev * 100) if total_rev > 0 else 0
    notas_emit = df_fin_filtered['notas_emitidas'].sum()
    
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f"<div class='metric-card'><div class='metric-label'>Total Vendido</div><div class='metric-value'>R$ {total_rev/1e6:.1f} Mi</div></div>", unsafe_allow_html=True)
    k2.markdown(f"<div class='metric-card'><div class='metric-label'>Total Lucro</div><div class='metric-value' style='color:#3fb950;'>R$ {total_lucro/1e6:.1f} Mi</div></div>", unsafe_allow_html=True)
    k3.markdown(f"<div class='metric-card'><div class='metric-label'>% Margem</div><div class='metric-value' style='color:#d2a8ff;'>{margem_pct:.1f}%</div></div>", unsafe_allow_html=True)
    k4.markdown(f"<div class='metric-card'><div class='metric-label'>Notas Emitidas</div><div class='metric-value' style='color:#ff7b72;'>{notas_emit:,}</div></div>", unsafe_allow_html=True)

    c_chart1, c_chart2 = st.columns([2, 1])
    
    with c_chart1:
        st.markdown("#### Evolução de Receita e Lucro")
        df_trend = df_fin_filtered.groupby('data')[['receita', 'lucro_operacional']].sum().reset_index()
        
        fig_area = go.Figure()
        fig_area.add_trace(go.Scatter(x=df_trend['data'], y=df_trend['receita'], fill='tozeroy', mode='lines', name='Receita', line=dict(color='#58a6ff')))
        fig_area.add_trace(go.Scatter(x=df_trend['data'], y=df_trend['lucro_operacional'], fill='tozeroy', mode='lines', name='Lucro', line=dict(color='#3fb950')))
        
        fig_area.update_layout(template='plotly_dark', plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', height=350, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig_area, use_container_width=True)
        
    with c_chart2:
        st.markdown("#### Total por Marca")
        df_marca = df_fin_filtered.groupby('marca')['receita'].sum().reset_index().sort_values('receita', ascending=True)
        fig_bar = px.bar(df_marca, x='receita', y='marca', orientation='h', color_discrete_sequence=['#8a2be2'])
        fig_bar.update_layout(template='plotly_dark', plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', height=350, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig_bar, use_container_width=True)

# ==========================================
# ABA 3: FLUXO DE CAIXA E DRE
# ==========================================
with tab3:
    st.markdown("### ⚖️ Demonstração do Resultado do Exercício (DRE)")
    
    # Resumo Geral baseado nos dados globais filtrados
    rec_total = df_fin_filtered['receita'].sum()
    cv_total = df_fin_filtered['custo_variavel'].sum()
    mc_total = rec_total - cv_total
    df_total = df_fin_filtered['despesa_fixa'].sum()
    lo_total = mc_total - df_total
    
    if rec_total > 0:
        # 1. Gráfico Waterfall (Cascata)
        fig_waterfall = go.Figure(go.Waterfall(
            name = "DRE", orientation = "v",
            measure = ["absolute", "relative", "total", "relative", "total"],
            x = ["Receita Bruta", "(-) Custos Variáveis", "Margem de Contrib.", "(-) Despesas Fixas", "Lucro Operacional"],
            textposition = "outside",
            text = [f"R$ {rec_total/1e6:.1f}M", f"-R$ {cv_total/1e6:.1f}M", f"R$ {mc_total/1e6:.1f}M", f"-R$ {df_total/1e6:.1f}M", f"R$ {lo_total/1e6:.1f}M"],
            y = [rec_total, -cv_total, mc_total, -df_total, lo_total],
            connector = {"line":{"color":"rgb(63, 63, 63)"}},
            decreasing = {"marker":{"color":"#ff7b72"}},
            increasing = {"marker":{"color":"#3fb950"}},
            totals = {"marker":{"color":"#58a6ff"}}
        ))
        
        fig_waterfall.update_layout(
            title = "Gráfico de Cascata - Composição do Lucro",
            template='plotly_dark', plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', height=400
        )
        st.plotly_chart(fig_waterfall, use_container_width=True)

        # 2. Tabela Matricial Avançada
        st.markdown("#### Matriz Financeira Consolidada por Fornecedor")
        dre = df_fin_filtered.groupby('fornecedor').agg(
            Receita=('receita', 'sum'),
            Custo_Variavel=('custo_variavel', 'sum'),
            Despesa_Fixa=('despesa_fixa', 'sum'),
            Lucro=('lucro_operacional', 'sum')
        ).reset_index()
        
        dre['Margem de Contribuição'] = dre['Receita'] - dre['Custo_Variavel']
        dre['% Margem'] = (dre['Margem de Contribuição'] / dre['Receita']) * 100
        dre['% Lucro Líquido'] = (dre['Lucro'] / dre['Receita']) * 100
        dre = dre[['fornecedor', 'Receita', 'Custo_Variavel', 'Margem de Contribuição', '% Margem', 'Despesa_Fixa', 'Lucro', '% Lucro Líquido']]
        
        def color_profit(val):
            color = '#3fb950' if val > 0 else '#ff7b72'
            return f'color: {color}; font-weight: bold;'
            
        st.dataframe(
            dre.style.format({
                'Receita': 'R$ {:,.2f}',
                'Custo_Variavel': 'R$ {:,.2f}',
                'Margem de Contribuição': 'R$ {:,.2f}',
                'Despesa_Fixa': 'R$ {:,.2f}',
                'Lucro': 'R$ {:,.2f}',
                '% Margem': '{:.1f}%',
                '% Lucro Líquido': '{:.1f}%'
            }).map(color_profit, subset=['% Lucro Líquido', 'Lucro']),
            use_container_width=True, hide_index=True
        )
    else:
        st.warning("Nenhum dado encontrado para os filtros selecionados.")
