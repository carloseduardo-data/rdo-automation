import requests
import pandas as pd
from datetime import datetime
import os

TOKEN = "seu_token_aqui"
headers = {"token": TOKEN, "Accept": "application/json"}

data_filtro = input("Digite a data (DD/MM/AAAA): ")
todos_relatorios = []

try:
    data_obj = datetime.strptime(data_filtro, "%d/%m/%Y")
    numero_semana = data_obj.isocalendar()[1]
    nome_arquivo = data_filtro.replace('/', '-')
except ValueError:
    print("Data inválida! Use o formato DD/MM/AAAA")
    exit()

def identificar_turno(horario_inicio, horario_fim):
    """Identifica turno baseado no horário de entrada"""
    if not horario_inicio:
        return "N/A"
    
    try:
        hora_inicio = int(horario_inicio.split(':')[0])
        if 5 <= hora_inicio < 15:
            return "Diurno"
        else:
            return "Noturno"
    except:
        return "N/A"

def criar_estrutura_pastas(numero_semana):
    base = "../base_dados"
    
    pastas = {
        'mao_obra': f"{base}/mao_de_obra/semana_{numero_semana}",
        'equipamentos': f"{base}/equipamentos/semana_{numero_semana}",
        'atividades': f"{base}/atividades/semana_{numero_semana}"
    }
    
    for nome, caminho in pastas.items():
        if not os.path.exists(caminho):
            os.makedirs(caminho)
            print(f"Pasta criada: {caminho}")
    
    return pastas

def salvar_excel(df, caminho_completo):
    if os.path.exists(caminho_completo):
        print(f"Arquivo já existe: {os.path.basename(caminho_completo)}")
        return None
    
    df.to_excel(caminho_completo, index=False)
    print(f"Arquivo salvo: {caminho_completo}")
    return caminho_completo

pastas = criar_estrutura_pastas(numero_semana)

print(f"\nBuscando relatórios de {data_filtro} (Semana {numero_semana})...")

try:
    # Busca todas as obras
    obras_response = requests.get(
        "https://api.exemplo.com/v1/obras",
        headers=headers,
        timeout=30
    )
    obras_response.raise_for_status()
    obras = obras_response.json()
    
    print(f"{len(obras)} obras encontradas")
    
    for i, obra in enumerate(obras, 1):
        id_obra = obra["_id"]
        nome_obra = obra.get("nome", "Sem nome")
        
        print(f"  [{i}/{len(obras)}] {nome_obra}")
        
        # Busca relatórios da obra
        relatorios_response = requests.get(
            f"https://api.exemplo.com/v1/obras/{id_obra}/relatorios",
            headers=headers,
            timeout=30
        )
        relatorios_response.raise_for_status()
        relatorios = relatorios_response.json()
        
        for rel in relatorios:
            if rel.get("data") == data_filtro:
                id_relatorio = rel["_id"]
                
                # Busca detalhes do relatório
                detalhe_response = requests.get(
                    f"https://api.exemplo.com/v1/obras/{id_obra}/relatorios/{id_relatorio}",
                    headers=headers,
                    timeout=30
                )
                detalhe_response.raise_for_status()
                detalhe = detalhe_response.json()
                
                detalhe['nome_obra'] = nome_obra
                todos_relatorios.append(detalhe)
                print(f"    Relatório encontrado")

except requests.exceptions.RequestException as e:
    print(f"Erro na requisição: {e}")
    exit()

if not todos_relatorios:
    print(f"\nNenhum relatório encontrado para {data_filtro}")
    exit()

print(f"\n{len(todos_relatorios)} relatório(s) encontrado(s)")

equipamentos_list = []
mao_de_obra_list = []
atividades_list = []

for relatorio in todos_relatorios:
    nome_obra = relatorio.get('nome_obra', 'N/A')
    data = relatorio.get('data', 'N/A')
    
    horario_trabalho = relatorio.get('horarioDeTrabalho', {})
    expediente_inicio = horario_trabalho.get('expedienteInicio', '')
    expediente_fim = horario_trabalho.get('expedienteFim', '')
    turno = identificar_turno(expediente_inicio, expediente_fim)
    
    # Processa equipamentos
    equipamentos = relatorio.get('equipamentos', [])
    for equip in equipamentos:
        equipamentos_list.append({
            'Obra': nome_obra,
            'Data': data,
            'Turno': turno,
            'Equipamento': equip.get('descricao', 'N/A'),
            'Quantidade': equip.get('quantidade', 0),
            'Horário Início': equip.get('horario', {}).get('inicio', 'N/A'),
            'Horário Fim': equip.get('horario', {}).get('fim', 'N/A'),
            'Total Horas': equip.get('horario', {}).get('total', 'N/A')
        })
    
    # Processa mão de obra
    mao_de_obra = relatorio.get('maoDeObra', {}).get('personalizada', [])
    for pessoa in mao_de_obra:
        mao_de_obra_list.append({
            'Obra': nome_obra,
            'Data': data,
            'Turno': turno,
            'Nome': pessoa.get('nome', 'N/A'),
            'Função': pessoa.get('funcao', 'N/A'),
            'Presença': 'Sim' if pessoa.get('presenca') else 'Não',
            'Hora Início': pessoa.get('horaInicio', 'N/A'),
            'Hora Fim': pessoa.get('horaFim', 'N/A'),
            'Horas Trabalhadas': pessoa.get('horasTrabalhadas', 'N/A'),
            'Categoria': pessoa.get('categoria', {}).get('descricao', 'N/A')
        })
    
    # Processa atividades
    atividades = relatorio.get('atividades', [])
    for ativ in atividades:
        atividades_list.append({
            'Obra': nome_obra,
            'Data': data,
            'Turno': turno,
            'Atividade': ativ.get('descricao', 'N/A'),
            'Status': ativ.get('status', {}).get('descricao', 'N/A'),
            'Observação': ativ.get('observacao', ''),
            'Porcentagem': ativ.get('porcentagem', 'N/A'),
            'Etapa': ativ.get('etapa', {}).get('descricao', 'N/A')
        })

print("\nSalvando arquivos...")

if equipamentos_list:
    df_equipamentos = pd.DataFrame(equipamentos_list)
    caminho = f"{pastas['equipamentos']}/equipamentos_{nome_arquivo}.xlsx"
    salvar_excel(df_equipamentos, caminho)

if mao_de_obra_list:
    df_mao_obra = pd.DataFrame(mao_de_obra_list)
    caminho = f"{pastas['mao_obra']}/mao_de_obra_{nome_arquivo}.xlsx"
    salvar_excel(df_mao_obra, caminho)

if atividades_list:
    df_atividades = pd.DataFrame(atividades_list)
    caminho = f"{pastas['atividades']}/atividades_{nome_arquivo}.xlsx"
    salvar_excel(df_atividades, caminho)

print(f"\nProcesso concluído! (Semana {numero_semana})")