"""Запускает обе программы при всех параметрах и сохраняет времена в results/raw.csv.

Актуальный интерфейс программ (так же их вызывают тесты из Course_Tests/utils.py):

    <программа> <алгоритм> <файл с матрицей> <число потоков> <s> <t>

где s и t - начальная и конечная вершины. C++/OpenMP печатает расстояние
и последней строкой - время выполнения в секундах, FPTL - расстояние и
строку "Algorithm time:" с временем в наносекундах.

FPTL-программа сама печатает "Algorithm time:" и время в наносекундах:
интерпретатор 2021 г. даёт getCurrentTime. Для Дейкстры это время без
чтения матрицы, для Беллмана-Форда - без чтения матрицы и без построения
списка рёбер. В CSV пишется одно время time (только алгоритм).
"""
import os
import re
import subprocess
import sys

import pandas as pd

from config import (ALGORITHMS, DATA_DIR, GRAPHS, PROGRAMS, RESULTS_DIR,
                    RUNS, THREADS, endpoints)


def get_time(impl, output):
    """Время выполнения (с) из вывода программы."""
    if impl == "cpp":
        # Время - последняя непустая строка вывода (после строки
        # "Время выполнения (с):"). Заголовок не ищем, чтобы не зависеть
        # от кодировки консоли.
        lines = [line for line in output.splitlines() if line.strip()]
        return float(lines[-1])
    # fptl: строка "Algorithm time: <наносекунды>"
    match = re.search(r"Algorithm time:\s*(\d+)", output)
    if match:
        return int(match.group(1)) / 1e9
    # запасной вариант для старых программ
    return float(re.search(r"Evaluation time:\s*([\d.]+)s", output).group(1))


def run_once(impl, program, algo, path, n_threads, s, t):
    """Один запуск программы; возвращает время выполнения в секундах."""
    command = [program, algo, path, str(n_threads), str(s), str(t)]
    # FPTL запускается через Python-обёртку course_fptl.py.
    if program.endswith(".py"):
        command.insert(0, sys.executable)
    result = subprocess.run(command, capture_output=True, text=True,
                            errors="replace")
    if result.returncode != 0:
        raise RuntimeError("Ошибка выполнения: " + " ".join(command) +
                           f"\nКод возврата: {result.returncode}" +
                           f"\n{result.stdout}\n{result.stderr}")
    return get_time(impl, result.stdout)


def run_all(algorithms=None, graphs=None, threads=None, out_path=None):
    """Полный перебор (реализация, алгоритм, граф, потоки, прогон).

    Параметры по умолчанию берутся из config; результаты (среднее время
    по RUNS прогонам) пишутся в CSV после каждого набора параметров.
    Возвращает DataFrame с результатами.
    """
    algorithms = ALGORITHMS if algorithms is None else algorithms
    graphs = GRAPHS if graphs is None else graphs
    threads = THREADS if threads is None else threads
    out_path = (os.path.join(RESULTS_DIR, "raw.csv") if out_path is None
                else out_path)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    rows = []
    for impl, program in PROGRAMS.items():
        for algo in algorithms:
            for graph in graphs:
                path = os.path.join(DATA_DIR, f"{graph}.txt")
                s, t = endpoints(graph)

                for n_threads in threads:
                    print(f"{impl} {algo} {graph} threads={n_threads}:",
                          end=" ", flush=True)
                    total = 0.0
                    for run in range(RUNS):
                        print(run, end=" ", flush=True)
                        total += run_once(impl, program, algo, path,
                                          n_threads, s, t)
                    mean_time = total / RUNS
                    print(f"-> {mean_time:.6f} с", flush=True)
                    rows.append({"impl": impl, "algo": algo, "graph": graph,
                                 "threads": n_threads, "time": mean_time})
                    pd.DataFrame(rows).to_csv(out_path, index=False)

    return pd.DataFrame(rows)


def main():
    run_all()
    print("Готово:", os.path.join(RESULTS_DIR, "raw.csv"))


if __name__ == "__main__":
    main()
