# 🚚 ERP Integrado: Otimização de Malha Logística & Controladoria Financeira

Este é um projeto avançado de **Supply Chain Analytics** e **Business Intelligence**, criado para simular o ecossistema de uma grande operação logística. Ele combina **Pesquisa Operacional (Otimização Matemática)** com **Visualização de Dados Financeiros**, tudo em um painel corporativo estilo *Dark Mode*.

## 🚀 O que este projeto resolve?
Empresas de logística enfrentam o desafio clássico de **Facility Location Problem (Problema de Localização de Instalações)**: "Dada uma demanda espalhada pelo país, quais Centros de Distribuição (CDs) eu devo abrir e qual cliente cada CD deve atender para minimizar o custo logístico?".

Este sistema não apenas resolve esse problema matematicamente, como também integra os resultados a um **módulo financeiro completo (DRE e Vendas)**, provando que a logística é o coração da margem de lucro de uma empresa.

## 🛠️ Tecnologias Utilizadas
- **Python**: Linguagem core do projeto.
- **PuLP**: Biblioteca de modelagem matemática (MILP) usada para encontrar a malha logística de menor custo.
- **Folium & Streamlit-Folium**: Mapeamento espacial interativo com rotas (PolyLines) e Mapas de Calor (HeatMaps).
- **Plotly**: Gráficos financeiros avançados (Área de Receita/Lucro e Gráfico Cascata/Waterfall para DRE).
- **Pandas & NumPy**: Motor de processamento de dados sintéticos.
- **Faker**: Geração de dados de clientes, fornecedores e faturamento realista.
- **Streamlit**: Framework de construção do Dashboard Executivo Web.

## 📁 Estrutura do Projeto
- `data_engine.py`: Script gerador de dados (Clientes, Coordenadas de CDs, Matriz de Distância e Histórico Financeiro).
- `optimizer.py`: O "cérebro" matemático. Recebe os dados e resolve a equação de minimização de custos logísticos usando o solver da PuLP.
- `app.py`: Código-fonte principal do Dashboard Streamlit, dividido em abas modulares.
- `assets/`: Diretório contendo a identidade visual (Logo AS Logística).
- `requirements.txt`: Dependências necessárias para rodar o projeto.

## ⚙️ Como Executar Localmente

**1. Clone o repositório:**
```bash
git clone https://github.com/seu-usuario/SupplyChain_Optimizer.git
cd SupplyChain_Optimizer
```

**2. Instale as dependências:**
```bash
pip install -r requirements.txt
```

**3. Gere o banco de dados sintético:**
```bash
python data_engine.py
```
*(Isso criará os arquivos `customers.csv`, `dcs.csv`, `distances.csv` e `financials.csv` com dados exclusivos para você).*

**4. Execute o Dashboard Executivo:**
```bash
python -m streamlit run app.py
```
Acesse o dashboard no seu navegador em `http://localhost:8501`.

## 📈 Principais Abas e Métricas
1. **🗺️ Otimização de Malha:** Mapa interativo Leaflet (Folium) mostrando a relação entre Demanda (HeatMap), Clientes atendidos e as Rotas Ótimas ligadas aos CDs abertos. Traz o Custo Logístico Total minimizado.
2. **📈 Análise de Vendas & Margem:** KPIs Globais de Receita, Lucro, Margem Percentual e volume de notas emitidas, aliados a gráficos de evolução temporal.
3. **⚖️ Fluxo de Caixa (DRE):** Gráfico Waterfall (Cascata) clássico de finanças demonstrando visualmente o caminho da Receita Bruta até o Lucro Operacional, e uma matriz detalhada por Fornecedor.
