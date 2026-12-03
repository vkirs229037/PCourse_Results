"""Генерирует входные графы в папку Data.

Поддерживаются два типа графов:
- обычные неориентированные графы (имя - просто размер: "20", "100", ...);
- бинарные деревья (имя = размер + "b": "20b", "100b", ...).

Все графы связные и взвешенные: веса рёбер от 1 до MAX_WEIGHT.
Формат файла Data/<имя>.txt - матрица смежности, числа разделены
пробелами; такой файл читают и C++/OpenMP, и FPTL (openFile).
0 вне диагонали означает отсутствие ребра, матрица симметричная.
Один и тот же файл читают обе реализации (C++/OpenMP и FPTL).
"""
import os

import numpy as np

from config import DATA_DIR, GRAPHS

MAX_WEIGHT = 10    # веса рёбер от 1 до MAX_WEIGHT; 0 в матрице = ребра нет

# Вероятность дополнительного ребра для пары несмежных вершин равна
# EDGE_PROBABILITY_SCALE / n. Ожидаемое число дополнительных рёбер тогда
# около EDGE_PROBABILITY_SCALE * n / 2, то есть всего примерно 2n рёбер
# и средняя степень порядка 4.
EDGE_PROBABILITY_SCALE = 2.0


def random_tree(rng, n, binary):
    """Связное дерево на n вершинах: каждая вершина v присоединяется к
    родителю с меньшим номером, поэтому дерево всегда связно и без циклов.

    Для binary родитель фиксирован: parent = (v - 1) // 2, то есть получается
    полное двоичное дерево (у каждой вершины не более двух потомков).
    Иначе родитель выбирается случайно среди уже добавленных вершин.
    """
    matrix = np.zeros((n, n), dtype=int)
    for v in range(1, n):
        if binary:
            parent = (v - 1) // 2
        else:
            parent = int(rng.integers(0, v))
        weight = int(rng.integers(1, MAX_WEIGHT + 1))
        matrix[v, parent] = weight
        matrix[parent, v] = weight   # неориентированное ребро
    return matrix


def random_connected_graph(rng, n):
    """Обычный неориентированный граф: случайное дерево (гарантирует
    связность) плюс случайные дополнительные рёбра, поэтому в отличие от
    дерева в графе есть циклы.

    Каждая пара ещё не смежных вершин получает ребро с вероятностью
    EDGE_PROBABILITY_SCALE / n, поэтому в графе появляются циклы, а средняя
    степень вершин растёт до примерно 4.
    """
    matrix = random_tree(rng, n, binary=False)

    pairs = np.triu_indices(n, k=1)
    free = matrix[pairs] == 0
    probability = min(1.0, EDGE_PROBABILITY_SCALE / n)
    chosen = free & (rng.random(len(free)) < probability)

    u, v = pairs[0][chosen], pairs[1][chosen]
    weights = rng.integers(1, MAX_WEIGHT + 1, size=len(u))
    matrix[u, v] = weights
    matrix[v, u] = weights
    return matrix


def save_graph(graph, seed=0):
    """Строит граф graph и сохраняет его матрицу смежности в Data/<graph>.txt.
    Возвращает путь к файлу."""
    n = int(graph.removesuffix("b"))
    binary = graph.endswith("b")

    rng = np.random.default_rng(seed)
    matrix = (random_tree(rng, n, binary) if binary
              else random_connected_graph(rng, n))

    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, f"{graph}.txt")
    np.savetxt(path, matrix, fmt="%d", delimiter=" ")
    return path


def main():
    for graph in GRAPHS:
        path = save_graph(graph)
        n = int(graph.removesuffix("b"))
        kind = "двоичное дерево" if graph.endswith("b") else "обычный граф"
        # Проверяем записанный файл: число рёбер = ненулевые элементы
        # над главной диагональю симметричной матрицы.
        matrix = np.loadtxt(path, dtype=int)
        edges = int(np.count_nonzero(np.triu(matrix, k=1)))
        print(f"Создан граф {graph}: {kind}, {n} вершин, {edges} рёбер")


if __name__ == "__main__":
    main()
