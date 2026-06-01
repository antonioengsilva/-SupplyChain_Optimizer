import pandas as pd
import pulp

def solve_facility_location(df_cust, df_dcs, df_dist, max_dcs=5):
    # Listas de índices
    customers = df_cust['customer_id'].tolist()
    dcs = df_dcs['dc_id'].tolist()
    
    # Dicionários de Parâmetros
    demand = df_cust.set_index('customer_id')['demand'].to_dict()
    capacity = df_dcs.set_index('dc_id')['capacity'].to_dict()
    fixed_cost = df_dcs.set_index('dc_id')['fixed_cost'].to_dict()
    
    # Matrizes de Custo e Distância
    transport_cost = {}
    dist_matrix = {}
    for _, row in df_dist.iterrows():
        c = row['customer_id']
        d = row['dc_id']
        if c not in transport_cost:
            transport_cost[c] = {}
            dist_matrix[c] = {}
        # Custo de transporte por unidade
        transport_cost[c][d] = row['transport_cost']
        dist_matrix[c][d] = row['distance_km']
        
    # Inicializa o Problema de Minimização
    prob = pulp.LpProblem("Capacitated_Facility_Location", pulp.LpMinimize)
    
    # Variáveis de Decisão
    # x[c][d] = 1 se o cliente c for atendido pelo CD d, 0 caso contrário
    x = pulp.LpVariable.dicts("assign", (customers, dcs), cat='Binary')
    
    # y[d] = 1 se o CD d for aberto, 0 caso contrário
    y = pulp.LpVariable.dicts("open_dc", dcs, cat='Binary')
    
    # Função Objetivo: Minimizar (Custo Fixo + Custo de Transporte)
    # Custo de transporte é o custo por KM * Demanda do Cliente
    prob += (
        pulp.lpSum(fixed_cost[d] * y[d] for d in dcs) + 
        pulp.lpSum(transport_cost[c][d] * demand[c] * x[c][d] for c in customers for d in dcs)
    )
    
    # Restrições
    # 1. Todo cliente deve ser atendido por exatamente 1 CD
    for c in customers:
        prob += pulp.lpSum(x[c][d] for d in dcs) == 1
        
    # 2. A demanda alocada a um CD não pode ultrapassar sua capacidade
    for d in dcs:
        prob += pulp.lpSum(demand[c] * x[c][d] for c in customers) <= capacity[d] * y[d]
        
    # 3. Limite máximo de CDs que podemos abrir
    prob += pulp.lpSum(y[d] for d in dcs) <= max_dcs
    
    # Resolve o modelo
    prob.solve(pulp.PULP_CBC_CMD(msg=False))
    
    # Extração dos resultados
    status = pulp.LpStatus[prob.status]
    
    assignments = []
    opened_dcs = []
    total_cost = 0
    
    if status == 'Optimal':
        total_cost = pulp.value(prob.objective)
        
        for d in dcs:
            if y[d].varValue is not None and y[d].varValue > 0.5:
                opened_dcs.append(d)
                
        for c in customers:
            for d in dcs:
                if x[c][d].varValue is not None and x[c][d].varValue > 0.5:
                    assignments.append({
                        'customer_id': c,
                        'dc_id': d,
                        'distance_km': dist_matrix[c][d],
                        'demand': demand[c],
                        'transport_cost': transport_cost[c][d] * demand[c]
                    })
                    
    return pd.DataFrame(assignments), opened_dcs, total_cost, status
