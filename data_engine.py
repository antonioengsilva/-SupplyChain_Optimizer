import pandas as pd
import numpy as np
import math
from faker import Faker
import json

# Função para calcular distância Haversine (em KM)
def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # Raio da Terra em KM
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def generate_network_data(num_customers=100, num_dcs=10):
    fake = Faker('pt_BR')
    Faker.seed(42)
    np.random.seed(42)
    
    # 1. Gerar Centros de Distribuição (CDs)
    capitais = [
        ("São Paulo", -23.5505, -46.6333),
        ("Rio de Janeiro", -22.9068, -43.1729),
        ("Belo Horizonte", -19.9167, -43.9345),
        ("Curitiba", -25.4284, -49.2733),
        ("Porto Alegre", -30.0346, -51.2177),
        ("Salvador", -12.9714, -38.5014),
        ("Recife", -8.0476, -34.8770),
        ("Fortaleza", -3.7172, -38.5431),
        ("Manaus", -3.1190, -60.0217),
        ("Brasília", -15.7942, -47.8822)
    ]
    
    dcs = []
    for i in range(num_dcs):
        city, lat, lon = capitais[i % len(capitais)]
        lat += np.random.normal(0, 0.5)
        lon += np.random.normal(0, 0.5)
        
        dcs.append({
            'dc_id': f'DC_{i+1:02d}',
            'city': city,
            'lat': lat,
            'lon': lon,
            'capacity': np.random.randint(5000, 15000),
            'fixed_cost': np.random.randint(100000, 300000)
        })
        
    df_dcs = pd.DataFrame(dcs)
    
    # 2. Gerar Clientes / Zonas de Demanda
    customers = []
    for i in range(num_customers):
        lat = np.random.uniform(-30, 0)
        lon = np.random.uniform(-60, -35)
        customers.append({
            'customer_id': f'CUST_{i+1:03d}',
            'state': fake.state_abbr(),
            'lat': lat,
            'lon': lon,
            'demand': np.random.randint(50, 1000)
        })
        
    df_customers = pd.DataFrame(customers)
    
    # 3. Gerar Matriz de Distâncias e Custos
    distances = []
    for _, cust in df_customers.iterrows():
        for _, dc in df_dcs.iterrows():
            dist_km = haversine(cust['lat'], cust['lon'], dc['lat'], dc['lon'])
            transport_cost = dist_km * 1.5
            distances.append({
                'customer_id': cust['customer_id'],
                'dc_id': dc['dc_id'],
                'distance_km': dist_km,
                'transport_cost': transport_cost
            })
            
    df_distances = pd.DataFrame(distances)
    
    # 4. NOVOS DADOS: Dados Financeiros (Vendas, Custos, Fornecedores)
    marcas = ["Adventure Works", "Proseware", "Wide World Importers", "Contoso", "Southridge Video", "Fabrikam", "Litware"]
    fornecedores = ["Moinho Dois Irmãos", "Santa Rosa Alimentos", "Kappa Bebidas", "King Coffee", "Atacado Doces"]
    meses_pt = {1: 'jan', 2: 'fev', 3: 'mar', 4: 'abr', 5: 'mai', 6: 'jun', 7: 'jul', 8: 'ago', 9: 'set', 10: 'out', 11: 'nov', 12: 'dez'}
    
    financials = []
    start_date = pd.to_datetime('2023-01-01')
    
    for i in range(24): # 24 meses de histórico
        current_date = start_date + pd.DateOffset(months=i)
        
        for f in fornecedores:
            for m in marcas:
                # Sazonalidade suave + Crescimento
                base_rev = np.random.randint(50000, 300000)
                seasonality = 1.0 + (math.sin(i * math.pi / 6) * 0.2) + (i * 0.02)
                
                receita = base_rev * seasonality
                custo_var = receita * np.random.uniform(0.35, 0.65)
                despesa_fixa = np.random.randint(15000, 45000)
                
                lucro = receita - custo_var - despesa_fixa
                notas_emitidas = int(receita / np.random.uniform(500, 1500))
                
                financials.append({
                    'data': current_date,
                    'ano': current_date.year,
                    'mes_num': current_date.month,
                    'mes_nome': meses_pt[current_date.month],
                    'marca': m,
                    'fornecedor': f,
                    'receita': receita,
                    'custo_variavel': custo_var,
                    'despesa_fixa': despesa_fixa,
                    'lucro_operacional': lucro,
                    'notas_emitidas': notas_emitidas
                })
                
    df_financials = pd.DataFrame(financials)
    
    return df_dcs, df_customers, df_distances, df_financials

if __name__ == "__main__":
    print("Gerando dados logísticos e financeiros...")
    df_dcs, df_cust, df_dist, df_fin = generate_network_data()
    
    df_dcs.to_csv("dcs.csv", index=False)
    df_cust.to_csv("customers.csv", index=False)
    df_dist.to_csv("distances.csv", index=False)
    df_fin.to_csv("financials.csv", index=False)
    print("Arquivos gerados com sucesso! (incluindo financials.csv)")
