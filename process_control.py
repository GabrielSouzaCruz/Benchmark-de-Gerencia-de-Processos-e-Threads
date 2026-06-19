import json
import time
from dataclasses import dataclass, field
from typing import List, Optional

# -----------------------------------------------------------------------------
# Definições de dados principais: TCB (Thread Control Block) e PCB
# -----------------------------------------------------------------------------
@dataclass
class TCB:
    tid: str
    pid: str  # Referência ao processo pai
    arrival_time: int
    cpu_time: int
    priority: int
    state: str = "Ready"  # Estados: Ready, Running, Blocked, Finished
    
    # --- Atributos de Controle para o Simulador e Métricas ---
    remaining_time: int = field(init=False)
    start_time: Optional[int] = None      # Para calcular Tempo de Resposta
    finish_time: Optional[int] = None     # Para calcular Turnaround
    wait_time: int = 0                    # Tempo total gasto na fila de Ready

    def __post_init__(self):
        # Quando a thread é criada, o tempo restante é igual ao tempo total de CPU
        self.remaining_time = self.cpu_time

@dataclass
class PCB:
    pid: str
    arrival_time: int
    cpu_time: int
    priority: int
    threads: List[TCB]
    state: str = "Ready"  # Ready, Running, Finished

    @property
    def num_threads(self) -> int:
        """Retorna o número de threads associadas a este processo."""
        return len(self.threads)

    @property
    def remaining_time(self) -> int:
        """Soma o tempo restante de todas as suas threads não finalizadas."""
        return sum(t.remaining_time for t in self.threads if t.state != "Finished")

    @property
    def is_finished(self) -> bool:
        """Verifica se o processo está finalizado (todas as threads concluídas)."""
        return all(t.state == "Finished" for t in self.threads)


def load_processes_from_json(filepath: str) -> List[PCB]:
    """Lê o arquivo JSON de entrada e converte em objetos PCB e TCB."""
    with open(filepath, 'r', encoding='utf-8') as file:
        data = json.load(file)

    process_list: List[PCB] = []

    for p_data in data.get('processes', []):
        threads: List[TCB] = []
        for t_data in p_data.get('threads', []):
            tcb = TCB(
                tid=t_data['tid'],
                pid=p_data['pid'],  # Injetamos o PID do processo pai aqui
                arrival_time=t_data['arrival_time'],
                cpu_time=t_data['cpu_time'],
                priority=t_data['priority']
            )
            threads.append(tcb)

        pcb = PCB(
            pid=p_data['pid'],
            arrival_time=p_data['arrival_time'],
            cpu_time=p_data['cpu_time'],
            priority=p_data['priority'],
            threads=threads
        )
        process_list.append(pcb)

    return process_list


class Simulator:
    def __init__(self, processes: List[PCB]):
        self.processes = processes
        self.current_time = 0
        self.ready_queue: List[TCB] = []       # Fila de threads prontas
        self.finished_threads: List[TCB] = []  # Threads que já concluíram a execução
        self.execution_order: List[str] = []   # Para registrar a saída: P1(T1) -> P2(T3)
        self.context_switches = 0

        # Extrai todas as threads de todos os processos para facilitar o controle de chegada
        self.all_threads: List[TCB] = []
        for p in self.processes:
            self.all_threads.extend(p.threads)

        # Ordena todas as threads pelo tempo de chegada para facilitar a entrada no simulador
        self.all_threads.sort(key=lambda t: t.arrival_time)

    def check_arrivals(self):
        """Verifica se há novas threads chegando no tempo atual e as coloca na fila de prontos."""
        arrived_now = [t for t in self.all_threads if t.arrival_time == self.current_time and t.state == "Ready"]
        for t in arrived_now:
            self.ready_queue.append(t)

    def run_fcfs(self):
        """Executa a simulação utilizando o algoritmo First-Come, First-Served."""
        print("Iniciando Simulação: FCFS")
        
        current_running_thread: Optional[TCB] = None

        # O loop continua enquanto houver threads não terminadas
        while len(self.finished_threads) < len(self.all_threads):
            # 1. Verifica quem chegou neste exato milissegundo
            self.check_arrivals()

            # 2. Se a CPU está livre e tem alguém na fila, pega o primeiro (FCFS)
            if current_running_thread is None and self.ready_queue:
                current_running_thread = self.ready_queue.pop(0)
                current_running_thread.state = "Running"
                
                # Registra o tempo de início para a métrica de Tempo de Resposta
                if current_running_thread.start_time is None:
                    current_running_thread.start_time = self.current_time
                
                # Registra a ordem de execução para a saída exigida pelo TP
                exec_label = f"{current_running_thread.pid}({current_running_thread.tid})"
                if not self.execution_order or self.execution_order[-1] != exec_label:
                    self.execution_order.append(exec_label)
                    self.context_switches += 1 # Conta a troca de contexto

            # 3. Executa a thread por 1 unidade de tempo (1 tique)
            if current_running_thread:
                current_running_thread.remaining_time -= 1

                # 4. Verifica se a thread terminou
                if current_running_thread.remaining_time == 0:
                    current_running_thread.state = "Finished"
                    current_running_thread.finish_time = self.current_time + 1 # Termina no fim deste tique
                    self.finished_threads.append(current_running_thread)
                    current_running_thread = None # Libera a CPU

            # 5. Para as threads que estão na fila de prontos esperando, incrementa o tempo de espera
            for t in self.ready_queue:
                t.wait_time += 1

            # Avança o relógio do sistema
            self.current_time += 1

        # Ajuste fino: a primeira execução não conta como troca de contexto no sentido estrito
        self.context_switches = max(0, self.context_switches - 1)
        
        self.print_results()

    def print_results(self):
        print("\n--- Resultados FCFS ---")
        print("Ordem de Execução: " + " -> ".join(self.execution_order))
        print(f"Tempo total de simulação: {self.current_time} ms")
        print(f"Trocas de contexto: {self.context_switches}")
        print("-----------------------\n")


class MultiLevelSimulator:
    def __init__(self, processes: List[PCB], process_algo: str, thread_algo: str, quantum: int = 2):
        self.all_processes = processes
        self.process_algo = process_algo   # 'FCFS', 'SJF', 'PRIORITY', 'RR', 'MULTILEVEL'
        self.thread_algo = thread_algo     # 'FCFS', 'SJF', 'PRIORITY', 'RR', 'MULTILEVEL'
        self.quantum = quantum

        self.current_time = 0
        self.context_switches = 0
        self.execution_order: List[str] = []

        # Controlo de Round Robin (Quantum)
        self.process_quantum_left = quantum
        self.thread_quantum_left = quantum

        # Entidades atualmente em execução
        self.current_process: Optional[PCB] = None
        self.current_thread: Optional[TCB] = None

    def get_ready_processes(self) -> List[PCB]:
        """Retorna os processos que já chegaram e não terminaram."""
        return [p for p in self.all_processes if p.arrival_time <= self.current_time and not p.is_finished]

    def get_ready_threads(self, process: PCB) -> List[TCB]:
        """Retorna as threads prontas de um processo específico."""
        return [t for t in process.threads if t.arrival_time <= self.current_time and t.state != "Finished"]

    def select_process(self, ready_processes: List[PCB]) -> Optional[PCB]:
        if not ready_processes:
            return None

        if self.process_algo == 'FCFS':
            ready_processes.sort(key=lambda p: p.arrival_time)
            return ready_processes[0]

        elif self.process_algo == 'SJF':
            ready_processes.sort(key=lambda p: p.remaining_time)
            return ready_processes[0]

        elif self.process_algo == 'PRIORITY':
            ready_processes.sort(key=lambda p: p.priority)
            return ready_processes[0]

        elif self.process_algo == 'RR':
            if self.current_process and self.current_process in ready_processes and self.process_quantum_left > 0:
                return self.current_process
            self.process_quantum_left = self.quantum
            ready_processes.sort(key=lambda p: p.arrival_time)
            if self.current_process in ready_processes:
                idx = ready_processes.index(self.current_process)
                return ready_processes[(idx + 1) % len(ready_processes)]
            return ready_processes[0]

        elif self.process_algo == 'MULTILEVEL':
            ready_processes.sort(key=lambda p: (p.priority, p.arrival_time))
            return ready_processes[0]

        return ready_processes[0]

    def select_thread(self, process: PCB, ready_threads: List[TCB]) -> Optional[TCB]:
        if not ready_threads:
            return None

        if self.thread_algo == 'FCFS':
            ready_threads.sort(key=lambda t: t.arrival_time)
            return ready_threads[0]

        elif self.thread_algo == 'SJF':
            ready_threads.sort(key=lambda t: t.remaining_time)
            return ready_threads[0]

        elif self.thread_algo == 'PRIORITY':
            ready_threads.sort(key=lambda t: t.priority)
            return ready_threads[0]

        elif self.thread_algo == 'RR':
            if self.current_thread and self.current_thread in ready_threads and self.thread_quantum_left > 0:
                return self.current_thread
            self.thread_quantum_left = self.quantum
            ready_threads.sort(key=lambda t: t.arrival_time)
            if self.current_thread in ready_threads:
                idx = ready_threads.index(self.current_thread)
                return ready_threads[(idx + 1) % len(ready_threads)]
            return ready_threads[0]

        elif self.thread_algo == 'MULTILEVEL':
            ready_threads.sort(key=lambda t: (t.priority, t.arrival_time))
            return ready_threads[0]

        return ready_threads[0]

    def run(self):
        start_benchmark_time = time.time()  # Medição exigida pelo enunciado

        total_threads_count = sum(len(p.threads) for p in self.all_processes)
        finished_threads_count = 0

        while finished_threads_count < total_threads_count:
            ready_processes = self.get_ready_processes()

            if not ready_processes:
                self.current_time += 1
                continue

            next_process = self.select_process(ready_processes)
            ready_threads = self.get_ready_threads(next_process)
            next_thread = self.select_thread(next_process, ready_threads)

            if next_thread != self.current_thread:
                if self.current_thread is not None:
                    self.context_switches += 1

                self.current_process = next_process
                self.current_thread = next_thread
                label = f"{self.current_process.pid}({self.current_thread.tid})"
                if not self.execution_order or self.execution_order[-1] != label:
                    self.execution_order.append(label)

            if self.current_thread.start_time is None:
                self.current_thread.start_time = self.current_time

            self.current_thread.remaining_time -= 1
            self.process_quantum_left -= 1
            self.thread_quantum_left -= 1

            self.current_time += 1

            if self.current_thread.remaining_time == 0:
                # Marca a thread como concluída quando o seu tempo restante chega a zero
                self.current_thread.state = "Finished"
                self.current_thread.finish_time = self.current_time
                finished_threads_count += 1
                self.current_thread = None
                # Reinicia o quantum para a próxima thread que entrará no loop
                self.thread_quantum_left = self.quantum

        end_benchmark_time = time.time()
        benchmark_duration = (end_benchmark_time - start_benchmark_time) * 1000

        metrics = self.show_metrics(benchmark_duration)
        return metrics

    def show_metrics(self, benchmark_duration: float):
        total_wait_time = 0.0
        total_response_time = 0.0
        total_turnaround = 0.0
        total_cpu_time = 0.0

        all_threads = [t for p in self.all_processes for t in p.threads]
        num_threads = len(all_threads)
        num_processes = len(self.all_processes)

        for t in all_threads:
            if t.start_time is None or t.finish_time is None:
                continue

            turnaround = t.finish_time - t.arrival_time
            response = t.start_time - t.arrival_time
            wait = turnaround - t.cpu_time

            total_turnaround += turnaround
            total_response_time += response
            total_wait_time += wait
            total_cpu_time += t.cpu_time

        avg_wait = total_wait_time / num_threads if num_threads else 0
        avg_response = total_response_time / num_threads if num_threads else 0
        avg_turnaround = total_turnaround / num_threads if num_threads else 0
        throughput = num_processes / self.current_time if self.current_time > 0 else 0
        cpu_utilization = (total_cpu_time / self.current_time) * 100 if self.current_time > 0 else 0

        print(f"\n--- Resultados: Processo({self.process_algo}) + Thread({self.thread_algo}) ---")
        print(f"Ordem de Execução: \n{' -> '.join(self.execution_order)}\n")
        print("Métricas")
        print(f"Tempo médio de espera: {avg_wait:.2f} ms")
        print(f"Tempo médio de resposta: {avg_response:.2f} ms")
        print(f"Turnaround médio: {avg_turnaround:.2f} ms")
        print(f"Throughput: {throughput:.2f} processos/ms")
        print(f"Utilização da CPU: {cpu_utilization:.2f}%")
        print(f"Trocas de contexto: {self.context_switches}")
        print(f"Tempo total da simulação: {self.current_time} ms")
        print(f"Tempo de execução do benchmark: {benchmark_duration:.4f} ms")

        return {
            "Combinação": f"{self.process_algo} | {self.thread_algo}",
            "Espera Média (ms)": round(avg_wait, 2),
            "Resposta Média (ms)": round(avg_response, 2),
            "Turnaround Médio (ms)": round(avg_turnaround, 2),
            "Throughput": round(throughput, 4),
            "Uso CPU (%)": round(cpu_utilization, 2),
            "Trocas de Contexto": self.context_switches,
            "Tempo Benchmark (ms)": round(benchmark_duration, 4)
        }
