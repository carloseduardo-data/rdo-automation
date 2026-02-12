import pandas as pd
import os
from datetime import datetime

def buscar_arquivos_por_data(pastas, data_busca):
    data_arquivo = data_busca.replace('/', '-')
    arquivos_encontrados = {}
    
    for tipo_pasta, caminho_base in pastas.items():
        arquivos_encontrados[tipo_pasta] = []
        
        if os.path.exists(caminho_base):
            for subpasta in os.listdir(caminho_base):
                caminho_subpasta = os.path.join(caminho_base, subpasta)
                
                if os.path.isdir(caminho_subpasta):
                    for arquivo in os.listdir(caminho_subpasta):
                        if arquivo.endswith('.xlsx') and data_arquivo in arquivo:
                            caminho_completo = os.path.join(caminho_subpasta, arquivo)
                            arquivos_encontrados[tipo_pasta].append(caminho_completo)
    
    return arquivos_encontrados

def filtrar_atividades_administrativas(df_atividades):
    if df_atividades.empty:
        return df_atividades
    
    filtros = [
        'intervalo para o almoço',
        'intervalo para jantar',
        'saída da frente de serviço',
        'chegada na frente de serviço',
        'dds funcional',
        'paradão de segurança',
        'momento de reflexão'
    ]
    
    mask = df_atividades['Atividade'].apply(
        lambda x: not any(filtro.lower() in str(x).lower() for filtro in filtros)
    )
    
    return df_atividades[mask].copy()

def resumir_atividades_por_turno(df_obra):
    if df_obra.empty:
        return {"Diurno": "Nenhuma atividade registrada.", "Noturno": None}
    
    resumos = {}
    
    if 'Turno' not in df_obra.columns:
        atividades_texto = []
        for _, row in df_obra.iterrows():
            atividade = row['Atividade']
            status = row['Status'].lower() if pd.notna(row['Status']) else 'sem status'
            atividades_texto.append(f"{atividade} {status}")
        resumos['Diurno'] = "Atividade: " + "; ".join(atividades_texto) + "."
        resumos['Noturno'] = None
        return resumos
    
    for turno in ['Diurno', 'Noturno']:
        df_turno = df_obra[df_obra['Turno'] == turno]
        
        if df_turno.empty:
            resumos[turno] = None
        else:
            atividades_texto = []
            for _, row in df_turno.iterrows():
                atividade = row['Atividade']
                status = row['Status'].lower() if pd.notna(row['Status']) else 'sem status'
                atividades_texto.append(f"{atividade} {status}")
            resumos[turno] = "Atividade: " + "; ".join(atividades_texto) + "."
    
    return resumos

def resumir_mao_de_obra(df_obra):
    if df_obra.empty:
        return "Nenhum colaborador registrado."
    
    funcoes = df_obra['Função'].value_counts()
    
    quantitativo = []
    for funcao, quantidade in funcoes.items():
        funcao_lower = funcao.lower()
        quantitativo.append(f"{quantidade} {funcao_lower}s")
    
    return "Quantitativo consolidado de colaboradores: " + "; ".join(quantitativo) + "."

def gerar_relatorio_consolidado(data_busca):
    pastas = {
        'atividades': '../base_dados/atividades',
        'equipamentos': '../base_dados/equipamentos',
        'mao_obra': '../base_dados/mao_de_obra'
    }
    
    pasta_saida = '../relatorios'
    if not os.path.exists(pasta_saida):
        os.makedirs(pasta_saida)
    
    print(f"\nBuscando arquivos para a data: {data_busca}")
    
    arquivos = buscar_arquivos_por_data(pastas, data_busca)
    
    df_atividades = pd.DataFrame()
    df_equipamentos = pd.DataFrame()
    df_mao_obra = pd.DataFrame()
    
    # Processa atividades
    if arquivos['atividades']:
        try:
            dfs_atividades = []
            for arq in arquivos['atividades']:
                df_temp = pd.read_excel(arq)
                dfs_atividades.append(df_temp)
            df_atividades = pd.concat(dfs_atividades, ignore_index=True)
            df_atividades = filtrar_atividades_administrativas(df_atividades)
            print(f"Atividades carregadas: {len(df_atividades)} linhas")
        except Exception as e:
            print(f"Erro ao ler atividades: {e}")
    
    # Processa equipamentos
    if arquivos['equipamentos']:
        try:
            dfs_equipamentos = []
            for arq in arquivos['equipamentos']:
                df_temp = pd.read_excel(arq)
                dfs_equipamentos.append(df_temp)
            df_equipamentos = pd.concat(dfs_equipamentos, ignore_index=True)
            print(f"Equipamentos carregados: {len(df_equipamentos)} linhas")
        except Exception as e:
            print(f"Erro ao ler equipamentos: {e}")
    
    # Processa mão de obra
    if arquivos['mao_obra']:
        try:
            dfs_mao_obra = []
            for arq in arquivos['mao_obra']:
                df_temp = pd.read_excel(arq)
                dfs_mao_obra.append(df_temp)
            df_mao_obra = pd.concat(dfs_mao_obra, ignore_index=True)
            print(f"Mão de obra carregada: {len(df_mao_obra)} linhas")
        except Exception as e:
            print(f"Erro ao ler mão de obra: {e}")
    
    # Identifica obras
    obras = set()
    if not df_atividades.empty and 'Obra' in df_atividades.columns:
        obras.update(df_atividades['Obra'].unique())
    if not df_equipamentos.empty and 'Obra' in df_equipamentos.columns:
        obras.update(df_equipamentos['Obra'].unique())
    if not df_mao_obra.empty and 'Obra' in df_mao_obra.columns:
        obras.update(df_mao_obra['Obra'].unique())
    
    if not obras:
        print("\nNenhuma obra encontrada nos dados")
        return
    
    print(f"\nGerando relatório consolidado para {len(obras)} obra(s)...")
    
    conteudo_completo = []
    
    for obra in sorted(obras):
        df_ativ_obra = df_atividades[df_atividades['Obra'] == obra] if not df_atividades.empty else pd.DataFrame()
        df_equip_obra = df_equipamentos[df_equipamentos['Obra'] == obra] if not df_equipamentos.empty else pd.DataFrame()
        df_mao_obra_obra = df_mao_obra[df_mao_obra['Obra'] == obra] if not df_mao_obra.empty else pd.DataFrame()
        
        resumos_atividades = resumir_atividades_por_turno(df_ativ_obra)
        resumo_mao_obra = resumir_mao_de_obra(df_mao_obra_obra)
        
        conteudo_completo.append(f"{obra}\n")
        
        if resumos_atividades['Diurno']:
            conteudo_completo.append(f"\n--- TURNO DIURNO ---")
            conteudo_completo.append(f"\n{resumos_atividades['Diurno']}")
        
        if resumos_atividades['Noturno']:
            conteudo_completo.append(f"\n\n--- TURNO NOTURNO ---")
            conteudo_completo.append(f"\n{resumos_atividades['Noturno']}")
        
        if not resumos_atividades['Diurno'] and not resumos_atividades['Noturno']:
            conteudo_completo.append(f"\nNenhuma atividade registrada.")
        
        conteudo_completo.append(f"\n{resumo_mao_obra}")
    
    data_formatada = data_busca.replace('/', '-')
    caminho_arquivo = os.path.join(pasta_saida, f"relatorio_consolidado_{data_formatada}.txt")
    
    with open(caminho_arquivo, 'w', encoding='utf-8') as f:
        f.write("\n".join(conteudo_completo))
    
    print(f"\nRelatório gerado: {caminho_arquivo}")

def validar_data(data_str):
    try:
        datetime.strptime(data_str, "%d/%m/%Y")
        return data_str
    except ValueError:
        return None

if __name__ == "__main__":
    print("="*60)
    print("GERADOR DE RELATÓRIO CONSOLIDADO")
    print("="*60)
    
    while True:
        data_input = input("\nDigite a data (DD/MM/AAAA): ").strip()
        
        if validar_data(data_input):
            gerar_relatorio_consolidado(data_input)
            
            continuar = input("\nGerar outro relatório? (s/n): ").strip().lower()
            if continuar != 's':
                print("\nPrograma finalizado")
                break
        else:
            print("Data inválida! Use o formato DD/MM/AAAA")