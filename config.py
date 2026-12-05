"""Общие константы для всех скриптов."""
import os

# Каталог со скриптами (Course_Results) и корень курса, в котором лежат
# репозитории Course_OpenMP, Course_FPTL и Course_Results.
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
REPOS_DIR = os.path.dirname(SCRIPTS_DIR)

DATA_DIR = os.path.join(SCRIPTS_DIR, "Data")
RESULTS_DIR = os.path.join(SCRIPTS_DIR, "results")

# Пути к запускаемым программам. Файлы лежат в своих репозиториях,
# а не в корне курса.
# На Windows C++-программа называется course.exe; FPTL запускается
# через Python-обёртку course_fptl.py (её же можно вызвать через
# course_fptl.cmd или course_fptl.ps1).
def _cpp_program():
    name = "course.exe" if os.name == "nt" else "course"
    default = os.path.join(REPOS_DIR, "Course_OpenMP", "build", "Release", name)
    return os.environ.get("CPP_EXE", default)


PROGRAMS = {
    "cpp": _cpp_program(),
    "fptl": os.environ.get(
        "FPTL_LAUNCHER",
        os.path.join(REPOS_DIR, "Course_FPTL", "course_fptl.py")),
}

# Алгоритмы, поддерживаемые обеими реализациями.
ALGORITHMS = ["dijkstra", "bellman_ford"]

# Число потоков (для FPTL - число блоков вычислений).
THREADS = list(range(1, 21))

# Входные графы. Имя = размер + признак бинарного дерева ("b" в конце).
# "100"  - плотный неориентированный граф на 100 вершинах, файл Data/100.txt;
# "100b" - двоичное дерево на 100 вершинах, файл Data/100b.txt.
# Плотность плотных графов задаётся в generate_graphs.py (DENSITY) или
# параметром --density при запуске генератора. Например, граф на 2000
# вершин можно создать командой
#     python generate_graphs.py 2000 --density 0.2
# и затем добавить "2000" в GRAPHS.
GRAPHS = ["1000", "1000b", "2500", "2500b", "5000", "5000b"]
#GRAPHS = ["5000b"]

# Число прогонов
RUNS = 10


def endpoints(graph):
    """Возвращает пару (s, t), между которыми ищется кратчайший путь:
    от вершины 0 до последней вершины графа."""
    return 0, int(graph.removesuffix("b")) - 1
