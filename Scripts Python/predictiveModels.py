import pandas as pd
from sqlalchemy import create_engine
from sklearn.ensemble import RandomForestClassifier
from arch import arch_model
from datetime import timedelta

# 1. Ligação à Base de Dados
engine_dw = create_engine('postgresql://postgres:postgres@localhost:5433/dw_energy_pt')

def carregar_dados(engine):
    """Extrai os dados reais da tabela de factos e dimensões meteorológicas."""
    query = """
    SELECT 
        f.timestamp_key,
        w.wind_speed_100m_kmh, 
        w.solar_radiation_w_m2,
        w.precipitation_mm,
        f.price_eur_mwh
    FROM fact_energy_market f
    INNER JOIN dim_weather w ON f.timestamp_key = w.timestamp_hour
    ORDER BY f.timestamp_key ASC
    """
    df = pd.read_sql(query, engine, parse_dates=['timestamp_key'])
    df.set_index('timestamp_key', inplace=True)
    return df

def obter_probabilidade_segura(modelo, X):
    """Garante que não dá erro se o modelo só tiver aprendido 1 classe."""
    classes = modelo.classes_
    if 1 in classes:
        idx = list(classes).index(1)
        return modelo.predict_proba(X)[0][idx]
    return 0.0

def prever_pico_preco(df, limite_preco=100):
    """Treina Random Forest para prever pico de preço amanhã."""
    df_diario = df.resample('D').mean(numeric_only=True)
    df_diario['pico_preco'] = (df_diario['price_eur_mwh'] > limite_preco).astype(int)
    
    df_diario['target_pico_amanha'] = df_diario['pico_preco'].shift(-1)
    df_modelo = df_diario.dropna()
    
    X = df_modelo[['wind_speed_100m_kmh', 'solar_radiation_w_m2']]
    y = df_modelo['target_pico_amanha']
    
    modelo_rf = RandomForestClassifier(n_estimators=100, random_state=42)
    modelo_rf.fit(X, y)
    
    ultimo_dia = df_diario.iloc[-1:]
    X_amanha = ultimo_dia[['wind_speed_100m_kmh', 'solar_radiation_w_m2']]
    
    prob = obter_probabilidade_segura(modelo_rf, X_amanha)
    
    # REMOVIDO o .date() para manter como Data e Hora (Timestamp)
    data_previsao = ultimo_dia.index[0] + timedelta(days=1)
    
    return pd.DataFrame({'date_key': [data_previsao], 'probabilidade_pico': [prob]})

def prever_volatilidade_garch(df, horizonte=30):
    """Ajusta GARCH(1,1) e prevê a volatilidade a 30 dias."""
    df_diario = df.resample('D').mean(numeric_only=True)
    df_diario['diferenca_preco'] = df_diario['price_eur_mwh'].diff().dropna()
    
    retornos = df_diario['diferenca_preco'].dropna() * 10
    
    modelo = arch_model(retornos, vol='Garch', p=1, q=1, mean='Constant', dist='Normal', rescale=False)
    resultado = modelo.fit(disp='off')
    
    previsao = resultado.forecast(horizon=horizonte)
    var_prevista = previsao.variance.iloc[-1].values
    volatilidade_prevista = (var_prevista ** 0.5) / 10
    
    # REMOVIDO o .date() para manter como Data e Hora (Timestamp)
    datas_futuras = [df_diario.index[-1] + timedelta(days=i) for i in range(1, horizonte + 1)]
    
    return pd.DataFrame({'date_key': datas_futuras, 'volatilidade_garch': volatilidade_prevista})

def prever_clima_amanha(df, limite_vento=20, limite_sol=300, limite_chuva=5):
    """Treina Modelos para probabilidade de Clima Intenso amanhã."""
    df_diario = df.resample('D').agg({
        'wind_speed_100m_kmh': 'mean',
        'solar_radiation_w_m2': 'mean',
        'precipitation_mm': 'sum' 
    }).dropna()
    
    df_diario['target_vento'] = (df_diario['wind_speed_100m_kmh'] > limite_vento).astype(int).shift(-1)
    df_diario['target_sol'] = (df_diario['solar_radiation_w_m2'] > limite_sol).astype(int).shift(-1)
    df_diario['target_chuva'] = (df_diario['precipitation_mm'] > limite_chuva).astype(int).shift(-1)
    
    df_modelo = df_diario.dropna()
    X = df_modelo[['wind_speed_100m_kmh', 'solar_radiation_w_m2', 'precipitation_mm']]
    
    config_rf = {'n_estimators': 100, 'random_state': 42}
    rf_vento = RandomForestClassifier(**config_rf).fit(X, df_modelo['target_vento'])
    rf_sol = RandomForestClassifier(**config_rf).fit(X, df_modelo['target_sol'])
    rf_chuva = RandomForestClassifier(**config_rf).fit(X, df_modelo['target_chuva'])
    
    ultimo_dia = df_diario.iloc[-1:]
    X_amanha = ultimo_dia[['wind_speed_100m_kmh', 'solar_radiation_w_m2', 'precipitation_mm']]
    
    data_previsao = ultimo_dia.index[0] + timedelta(days=1)
    
    return pd.DataFrame({
        'date_key': [data_previsao],
        'prob_vento_intenso': [obter_probabilidade_segura(rf_vento, X_amanha)],
        'prob_sol_intenso': [obter_probabilidade_segura(rf_sol, X_amanha)],
        'prob_chuva_intensa': [obter_probabilidade_segura(rf_chuva, X_amanha)]
    })

def executar_pipeline_ml():
    print("A carregar dados para os modelos...")
    df = carregar_dados(engine_dw)
    
    print("A gerar KPI de Probabilidade de Pico de Preço (Random Forest)...")
    df_kpi = prever_pico_preco(df)
    
    print("A gerar previsão de Volatilidade a 30 dias (GARCH)...")
    df_garch = prever_volatilidade_garch(df, horizonte=30)
    
    print("A gerar KPIs Meteorológicos - Vento, Sol, Chuva (Random Forests)...")
    df_clima = prever_clima_amanha(df)
    
    print("A gravar resultados no Data Warehouse...")
    df_kpi.to_sql('fact_previsoes_kpi', con=engine_dw, if_exists='replace', index=False)
    df_garch.to_sql('fact_previsoes_garch', con=engine_dw, if_exists='replace', index=False)
    df_clima.to_sql('fact_previsoes_clima', con=engine_dw, if_exists='replace', index=False)
    
    print("Pipeline de Machine Learning executado com sucesso!")

if __name__ == "__main__":
    executar_pipeline_ml()