from collections import deque


def bfs_nearest(city, start, targets):
    """
    Breadth-first search from `start` until any place in `targets` is reached.

    BFS finds the target with the fewest road segments from `start`.
    Returns (path, km):
      path -> list of places from start to the nearest target
      km   -> real road distance of that path
    Returns (None, 0) if no target can be reached.
    """
    targets = set(targets)
    parent = {start: None}          # also serves as the visited set
    queue = deque([start])

    while queue:
        current = queue.popleft()

        if current in targets:
            # walk back through parents to rebuild the path
            path = []
            node = current
            while node is not None:
                path.append(node)
                node = parent[node]
            path.reverse()
            return path, city.path_length(path)

        for neighbour, _ in city.graph[current]:
            if neighbour not in parent:
                parent[neighbour] = current
                queue.append(neighbour)

    return None, 0
