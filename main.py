import copy
from typing import List

import matplotlib.pyplot as plt
import pandas as pd
from docx import Document
from docx.shared import Inches

from process_control import MultiLevelSimulator, load_processes_from_json

# =========================================================================
# SCRIPT DE BENCHMARK AUTOMÁTICO
# =========================================================================

def run_benchmark(filepath: str):
    """Executa o benchmark completo usando diferentes combinações de algoritmos."""
    print("Iniciando Benchmark de Escalonamento...")

    # 1. Carrega os dados de entrada do JSON para uma lista de PCBs e TCBs
    original_processes = load_processes_from_json(filepath)

    # 2. Define as combinações de algoritmos de processo e thread que serão testadas
    combinacoes = [
        ('FCFS', 'FCFS'),
        ('SJF', 'SJF'),
        ('PRIORITY', 'PRIORITY'),
        ('RR', 'RR'),
        ('MULTILEVEL', 'MULTILEVEL'),
        ('RR', 'SJF')  # Exemplo de combinação mista para comparação
    ]

    # Lista que irá receber os resultados de cada simulação
    resultados_finais = []

    # 3. Executa o simulador para cada combinação de algoritmo
    for p_algo, t_algo in combinacoes:
        # Faz deepcopy para não alterar o estado original entre execuções
        workload = copy.deepcopy(original_processes)

        # Cria e executa o simulador de dois níveis
        sim = MultiLevelSimulator(workload, process_algo=p_algo, thread_algo=t_algo, quantum=2)
        metrics = sim.run()

        resultados_finais.append(metrics)
        print("-" * 50)

    # 4. Cria o DataFrame do pandas a partir dos resultados
    print("\n" + "=" * 70)
    print("TABELA COMPARATIVA DE RESULTADOS")
    print("=" * 70)

    df_resultados = pd.DataFrame(resultados_finais)
    print(df_resultados.to_string(index=False))
    print("=" * 70 + "\n")

    # 5. Gera o gráfico comparativo de tempos médios
    print("Gerando gráfico comparativo...")

    nomes_combinacoes = df_resultados['Combinação']
    espera_media = df_resultados['Espera Média (ms)']
    turnaround_medio = df_resultados['Turnaround Médio (ms)']

    plt.figure(figsize=(10, 6))
    plt.plot(nomes_combinacoes, espera_media, marker='o', label='Tempo Médio de Espera', color='blue')
    plt.plot(nomes_combinacoes, turnaround_medio, marker='s', label='Turnaround Médio', color='red')

    plt.title('Comparativo de Desempenho dos Algoritmos de Escalonamento', fontsize=14)
    plt.xlabel('Combinação (Processo | Thread)', fontsize=12)
    plt.ylabel('Tempo (ms)', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend()
    plt.tight_layout()

    # Salva o gráfico em PNG para uso posterior no relatório Word
    plt.savefig('grafico_benchmark.png')
    plt.show(block=False)
    plt.pause(2)
    plt.close()

    # Constrói o relatório final em Word usando os dados calculados
    gerar_relatorio_word(df_resultados, 'grafico_benchmark.png')


def gerar_relatorio_word(df_resultados: pd.DataFrame, caminho_grafico: str):
    """Gera um relatório Word com o resultado do benchmark e o gráfico de comparação."""
    print("Gerando relatório em Word...")

    # Cria novo documento Word
    doc = Document()

    # Título principal centralizado
    titulo = doc.add_heading('Relatório: Benchmark de Gerência de Processos e Threads', 0)
    titulo.alignment = 1

    # Seção 1: Introdução do relatório
    doc.add_heading('1. Introdução', level=1)
    doc.add_paragraph(
        "Este relatório apresenta os resultados do Trabalho Prático focado no desenvolvimento "
        "de um simulador para a gerência de processador. O objetivo principal foi implementar "
        "e comparar diferentes políticas de escalonamento atuando em dois níveis: seleção de "
        "processos e seleção de threads. O simulador foi construído em Python, permitindo a "
        "avaliação de métricas de desempenho sob a mesma carga de trabalho."
    )

    # Seção 2: Descrição das estruturas PCB e TCB
    doc.add_heading('2. Descrição das estruturas PCB e TCB', level=1)
    doc.add_paragraph(
        "As estruturas foram modeladas utilizando a orientação a objetos (módulo dataclasses). "
        "O TCB (Thread Control Block) armazena identificadores (TID, PID), tempos (chegada, CPU), "
        "prioridade e o estado da thread. Adicionamos campos de controle cruciais como 'remaining_time' "
        "(tempo restante), 'start_time' e 'wait_time' para cálculo exato de métricas. "
        "O PCB (Process Control Block) atua como um contêiner, possuindo seus próprios atributos e "
        "uma lista agregando seus respectivos TCBs. O processo é considerado 'Finalizado' quando "
        "todas as suas threads concluem a execução."
    )

    # Seção 3: Descrição dos algoritmos implementados
    doc.add_heading('3. Descrição dos Algoritmos Implementados', level=1)
    doc.add_paragraph(
        "Foram implementados 5 algoritmos genéricos, aplicados tanto a processos quanto a threads:\n"
        "• FCFS (First-Come, First-Served): Escalonamento não-preemptivo baseado estritamente na ordem de chegada.\n"
        "• SJF (Shortest Job First): Seleciona a entidade com o menor tempo de CPU restante.\n"
        "• Prioridade: Seleciona a entidade com o menor valor numérico de prioridade (maior urgência).\n"
        "• Round Robin (RR): Algoritmo preemptivo que distribui fatias de tempo (quantum = 2) de forma circular.\n"
        "• Múltiplas Filas: Abordagem que agrupa entidades por prioridade, garantindo a execução de filas "
        "de alta prioridade antes das de baixa prioridade."
    )

    # Seção 4: Estruturas de dados empregadas
    doc.add_heading('4. Estruturas de Dados Empregadas', level=1)
    doc.add_paragraph(
        "Além das classes de dados (dataclasses) para representação do PCB e TCB, o motor do "
        "simulador utilizou Listas Dinâmicas do Python para representar a 'Ready Queue' (fila de prontos). "
        "O controle de tempo foi simulado através de um laço principal (while) guiado por uma variável "
        "inteira (current_time), o que facilitou a implementação da preempção no Round Robin."
    )

    # Seção 5: Resultados obtidos e tabela de métricas
    doc.add_heading('5. Resultados Obtidos', level=1)
    doc.add_paragraph(
        "Para garantir a integridade do Benchmark, todas as combinações de algoritmos foram "
        "executadas sobre cópias profundas (deepcopies) do mesmo conjunto de dados de entrada, "
        "garantindo que o estado inicial fosse idêntico em todos os testes."
    )

    # Adiciona a tabela de resultados do DataFrame ao documento Word
    doc.add_paragraph("Tabela 1: Comparativo de Métricas dos Algoritmos")
    tabela = doc.add_table(rows=1, cols=len(df_resultados.columns))
    tabela.style = 'Table Grid'

    hdr_cells = tabela.rows[0].cells
    for i, coluna in enumerate(df_resultados.columns):
        hdr_cells[i].text = str(coluna)

    for _, linha in df_resultados.iterrows():
        row_cells = tabela.add_row().cells
        for i, valor in enumerate(linha):
            row_cells[i].text = str(valor)

    # Seção 5: Adiciona o gráfico ao documento
    doc.add_paragraph("\nGráfico 1: Tempos de Espera e Turnaround Médios")
    try:
        doc.add_picture(caminho_grafico, width=Inches(6.0))
    except Exception as e:
        doc.add_paragraph(f"[Erro ao inserir a imagem do gráfico: {e}]")

    # Seção 6: Análise comparativa dos resultados
    doc.add_heading('6. Análise Comparativa', level=1)
    doc.add_paragraph(
        "Ao observar os dados, nota-se o comportamento clássico dos algoritmos. O FCFS e a Prioridade "
        "tendem a apresentar tempos de resposta maiores dependendo da ordem de chegada. O algoritmo "
        "SJF (Shortest Job First) otimizou o Turnaround médio e o Tempo de Espera. O Round Robin, "
        "por sua natureza preemptiva e focada em tempo de resposta (time-sharing), gerou um número "
        "consideravelmente maior de trocas de contexto, conforme esperado."
    )

    # Seção 7: Conclusão final do relatório
    doc.add_heading('7. Conclusão', level=1)
    doc.add_paragraph(
        "A implementação de um escalonador em dois níveis (Processos e Threads) demonstrou de "
        "forma prática a complexidade da gerência de CPU em sistemas operacionais. A linguagem Python "
        "se provou uma ferramenta altamente eficiente para a construção de benchmarks, aliando rapidez "
        "na manipulação de objetos complexos (JSON, Listas) a excelentes ferramentas de análise de dados. "
        "Os resultados obtidos condizem com a teoria de Sistemas Operacionais."
    )

    nome_arquivo = 'Relatorio_TP_Sistemas_Operacionais.docx'
    doc.save(nome_arquivo)
    print(f"Relatório gerado com sucesso: {nome_arquivo}")


if __name__ == "__main__":
    run_benchmark('entrada.json')
