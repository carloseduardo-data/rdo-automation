# 🏗️ RDO API Automation

Automação desenvolvida para extrair e consolidar Relatórios Diários de Obra (RDO) de múltiplas obras através de integração com API REST.

## 💡 Sobre o Projeto

Sistema criado para otimizar o processo de coleta e análise de dados de obras, automatizando tarefas que anteriormente eram feitas manualmente.

**Problema resolvido:** Consolidação manual de relatórios de 10+ obras consumia horas diárias.

**Solução:** Script Python que extrai, processa e gera relatórios consolidados em minutos.

## 🎯 Funcionalidades

### Extração Automatizada
- Conexão com API REST para busca de relatórios
- Organização automática por semana
- Categorização por turno (Diurno/Noturno)
- Exportação estruturada em Excel

### Processamento Inteligente
- Filtragem de atividades administrativas
- Separação por tipo: Atividades, Equipamentos e Mão de Obra
- Consolidação de múltiplas obras em relatório único
- Geração de quantitativos por função

## 🛠️ Tecnologias

- **Python 3.x**
- **Pandas** - Manipulação e análise de dados
- **Requests** - Comunicação com API REST
- **OpenPyXL** - Geração de arquivos Excel

## 📊 Pipeline de Dados

```
API REST → Extração → Processamento → Excel/TXT
            ↓
    [Múltiplas Obras]
            ↓
    [Filtros e Regras]
            ↓
    [Relatório Consolidado]
```

## 🎨 Estrutura do Código

```python
# Exemplo simplificado do fluxo
obras = buscar_obras_api()
for obra in obras:
    relatorios = buscar_relatorios(obra, data)
    dados = processar_dados(relatorios)
    exportar_excel(dados)
consolidar_relatorio(todas_obras)
```

## 📈 Resultados

- ⏱️ Redução de **90%** no tempo de consolidação
- 📊 Dados padronizados e estruturados
- 🔄 Processo replicável e escalável
- 📁 Organização automática por semanas

## 📁 Estrutura

```
├── src/
│   ├── extrair_rdo.py      # API integration & data extraction
│   ├── resumo_rdo.py       # Data processing & reporting
│   └── requirements.txt    # Dependencies
└── README.md
```

## 🔍 Conceitos Aplicados

- REST API integration
- Data extraction & transformation (ETL)
- Automated reporting
- File organization patterns
- Business logic filtering

## 📝 Nota

Este projeto foi desenvolvido para integração específica com sistema interno.

---

**Desenvolvido como solução de automação para gerenciamento de obras** 🏗️"# rdo-automation" 
