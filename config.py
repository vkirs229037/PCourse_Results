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
PROGRAMS = {
    "cpp": os.path.join(REPOS_DIR, "Course_OpenMP", "build", "course"),
    "fptl": os.path.join(REPOS_DIR, "Course_FPTL", "course_fptl"),
}

# Алгоритмы, поддерживаемые обеими реализациями.
ALGORITHMS = ["dijkstra", "bellman_ford"]

# Число потоков (для FPTL - число блоков вычислений).
THREADS = list(range(1, 21))

# Входные графы. Имя = размер + признак бинарного дерева ("b" в конце).
# "100"  - обычный неориентированный граф на 100 вершинах, файл Data/100.txt
# "100b" - двоичное дерево на 100 вершинах, файл Data/100b.txt
GRAPHS = ["20", "20b", "50", "50b", "100", "100b", "500", "500b"]

# Число прогонов
RUNS = 10


def endpoints(graph):
    """Возвращает пару (s, t), между которыми ищется кратчайший путь:
    от вершины 0 до последней вершины графа."""
    return 0, int(graph.removesuffix("b")) - 1
