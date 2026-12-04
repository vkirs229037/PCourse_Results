"""Генерирует входные графы в папку Data.

Поддерживаются два типа графов:
- плотные неориентированные графы (имя - просто размер: "20", "100", ...);
  случайное дерево гарантирует связность, остальные пары вершин
  соединяются ребром с вероятностью DENSITY (по умолчанию 0.2);
- двоичные деревья (имя = размер + "b": "20b", "100b", ...).

Все графы связные и взвешенные: веса рёбер от 1 до MAX_WEIGHT.
Формат файла Data/<имя>.txt - матрица смежности, числа разделены
пробелами; такой файл читают и C++/OpenMP, и FPTL (openFile).
0 вне диагонали означает отсутствие ребра, матрица симметричная.
Один и тот же файл читают обе реализации (C++/OpenMP и FPTL).

Плотность и список графов можно задать при запуске:
    python generate_graphs.py --density 0.1
    python generate_graphs.py 2000 2000b --density 0.05
Без аргументов генерируются графы из config.GRAPHS.
"""
import argparse
import os

import numpy as np

from config import DATA_DIR, GRAPHS

MAX_WEIGHT = 10    # веса рёбер от 1 до MAX_WEIGHT; 0 в матрице = ребра нет

# Доля всех возможных пар вершин, которые соединяются ребром в плотном
# графе. 0.2 соответствует средней степени порядка 0.2 * (n - 1).
DENSITY = 0.2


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


def random_dense_graph(rng, n, density=DENSITY):
    """Плотный неориентированный граф: случайное дерево (гарантирует
    связность) плюс каждое ещё не добавленное ребро с вероятностью density.

    Пары перебираются по строкам, чтобы не строить массивы размера n^2/2:
    при n порядка нескольких тысяч это заметно экономит память.
    """
    matrix = random_tree(rng, n, binary=False)

    for u in range(n - 1):
        span = n - u - 1
        chosen = rng.random(span) < density
        vs = np.nonzero(chosen)[0] + u + 1
        if vs.size == 0:
            continue

        # Рёбра дерева уже есть; их веса не перезаписываем.
        vs = vs[matrix[u, vs] == 0]
        if vs.size == 0:
            continue

        weights = rng.integers(1, MAX_WEIGHT + 1, size=vs.size)
        matrix[u, vs] = weights
        matrix[vs, u] = weights
    return matrix


def save_graph(graph, seed=0, density=DENSITY):
    """Строит граф graph и сохраняет его матрицу смежности в Data/<graph>.txt.
    Возвращает путь к файлу."""
    n = int(graph.removesuffix("b"))
    binary = graph.endswith("b")

    rng = np.random.default_rng(seed)
    matrix = (random_tree(rng, n, binary) if binary
              else random_dense_graph(rng, n, density))

    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, f"{graph}.txt")
    # newline="\n" - чтобы и в Windows файл оставался с LF:
    # так его одинаково читают C++ и FPTL.
    with open(path, "w", encoding="ascii", newline="\n") as f:
        np.savetxt(f, matrix, fmt="%d", delimiter=" ")
    return path


def main():
    parser = argparse.ArgumentParser(
        description="Генерация плотных графов и двоичных деревьев.")
    parser.add_argument(
        "graphs", nargs="*",
        help="имена графов; по умолчанию берутся GRAPHS из config.py")
    parser.add_argument(
        "--density", type=float, default=DENSITY,
        help=f"доля возможных рёбер для плотного графа (по умолчанию {DENSITY})")
    parser.add_argument("--seed", type=int, default=0,
                        help="начальное значение генератора (по умолчанию 0)")
    args = parser.parse_args()

    if not 0.0 < args.density <= 1.0:
        parser.error("--density должна быть в интервале (0, 1]")

    for graph in (args.graphs or GRAPHS):
        path = save_graph(graph, seed=args.seed, density=args.density)
        n = int(graph.removesuffix("b"))
        binary = graph.endswith("b")
        kind = "двоичное дерево" if binary else f"плотный граф (p={args.density:g})"

        # Проверяем записанный файл: число рёбер = половина ненулевых
        # элементов симметричной матрицы.
        matrix = np.loadtxt(path, dtype=int)
        edges = int(np.count_nonzero(matrix)) // 2
        print(f"Создан граф {graph}: {kind}, {n} вершин, {edges} рёбер")


if __name__ == "__main__":
    main()
