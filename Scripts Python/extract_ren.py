import requests
import pandas as pd
import sys
import os

def extrair_para_csv(data_alvo):
    url = f"https://servicebus.ren.pt/datahubapi/electricity/ElectricityProductionBreakdownDaily?culture=pt-PT&date={data_alvo}"
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    # Substitui pelo teu caminho exato se for diferente
    caminho_csv = r"C:\Users\eduar\Desktop\TAD\Energy-Market-Intelligence-Dashboard\ren_raw.csv"
    
    try:
        r = requests.get(url, headers=headers)
        if r.status_code == 200:
            dados = r.json()
            
            # --- A CORREÇÃO: Encontrar a lista correta ---
            if isinstance(dados, dict) and 'series' in dados:
                lista_series = dados['series']
            elif isinstance(dados, list):
                lista_series = dados
            else:
                lista_series = []
            # ---------------------------------------------
                
            df = pd.DataFrame({'timestamp': pd.date_range(start=data_alvo, periods=96, freq='15min')})
            
            encontrou_dados = False
            for serie in lista_series:
                if isinstance(serie, dict): # Garante que estamos a ler um bloco válido
                    nome = serie.get('name')
                    # Garante que tem os 96 períodos de 15 min
                    if nome in ['Eólica', 'Solar', 'Hídrica'] and len(serie.get('data', [])) == 96:
                        df[nome] = serie.get('data')
                        encontrou_dados = True
            
            if encontrou_dados:
                escreve_cabecalho = not os.path.exists(caminho_csv)
                df.to_csv(caminho_csv, mode='a', index=False, sep=';', header=escreve_cabecalho)
                print(f"Sucesso: Dados de {data_alvo} gravados no CSV.")
            else:
                print(f"Aviso: A API não devolveu dados úteis para o dia {data_alvo}.")
        else:
             print(f"Erro da API: Status {r.status_code}")
             
    except Exception as e:
        print(f"Erro no dia {data_alvo}: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        extrair_para_csv(sys.argv[1])
    else:
        print("Erro: Data não fornecida.")