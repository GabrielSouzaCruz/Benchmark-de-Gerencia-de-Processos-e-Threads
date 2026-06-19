# Trabalho Prático: Benchmark de Gerência de Processos e Threads ⏱️🖥️

**Instituto Federal do Sul de Minas (IFSULDEMINAS) - Campus Machado** **Curso:** Sistemas de Informação  
**Disciplina:** Sistemas Operacionais  

Este projeto é um simulador acadêmico desenvolvido para implementar um sistema de escalonamento em dois níveis (Processos e Threads) e realizar um benchmark de desempenho comparando diferentes algoritmos tradicionais.

## 📌 Sobre o Projeto

O simulador modela o comportamento de uma CPU processando tarefas através de **Process Control Blocks (PCB)** e **Thread Control Blocks (TCB)**. O sistema executa testes com a mesma carga de trabalho (Data State) extraída de um arquivo JSON e gera métricas detalhadas sobre o desempenho de cada combinação de algoritmos.

**Algoritmos Implementados (para Processos e Threads):**
1. FCFS (First-Come, First-Served)
2. SJF (Shortest Job First)
3. Escalonamento por Prioridade
4. Round Robin (com Quantum = 2)
5. Múltiplas Filas (Baseado em Prioridade)

## 📂 Estrutura de Arquivos

Para que o programa funcione corretamente, certifique-se de que os seguintes arquivos estão no mesmo diretório:

* `main.py`: Script principal que carrega os dados, executa as combinações de benchmark e gera os relatórios finais.
* `process_control.py`: Contém as estruturas de dados (PCB e TCB) e a classe do Motor de Simulação (`MultiLevelSimulator`).
* `entrada.json`: Arquivo de banco de dados com a carga de trabalho inicial.

## 🛠️ Tecnologias e Pré-requisitos

O projeto foi desenvolvido em **Python 3.x**. É necessário ter o Python instalado na sua máquina, além do gerenciador de pacotes `pip`.

O projeto utiliza três bibliotecas externas para geração de tabelas, gráficos e exportação do relatório. Para instalá-las, abra o terminal na pasta do projeto e execute:

```bash
pip install pandas matplotlib python-docx
```

## 🚀 Como Executar o Programa

1. Abra o terminal (ou prompt de comando).
2. Navegue até a pasta onde os arquivos do projeto estão salvos.
3. Certifique-se de que as dependências foram instaladas.
4. Execute o arquivo principal com o comando:

```bash
python main.py
```

## 📊 Resultados Gerados

Ao finalizar a execução, o benchmark gerará três saídas automaticamente:

1. **Saída no Terminal:** Ordem de execução e Tabela Comparativa de métricas.
2. **Gráfico Visual (`grafico_benchmark.png`):** Comparativo de Tempo de Espera e Turnaround.
3. **Relatório em Documento (`Relatorio_TP_Sistemas_Operacionais.docx`):** Um arquivo Word pré-formatado contendo a análise técnica e os resultados.

---

## 👥 Autores (Grupo)

* **Gabriel de Souza Cruz**
* **Yasmin Prado Dias Santos**
* **Alisson Henrique dos Santos Nascimento**
