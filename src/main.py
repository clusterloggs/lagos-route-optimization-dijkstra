import heapq
from collections import defaultdict
from typing import Dict, List, Tuple, Optional

import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx



df = pd.read_excel("./dataset/dataset.xlsx")

df["start"] = df["start"].str.strip().str.lower()
df["end"]   = df["end"].str.strip().str.lower()



def build_graph(df: pd.DataFrame) -> Dict[str, List[Tuple[str, float, float]]]:
    """
    Build adjacency list:
    graph[start] = [(end, time, cost), ...]
    """
    graph = defaultdict(list)
    for _, row in df.iterrows():
        graph[row["start"]].append(
            (row["end"], row["time"], row["cost"])
        )
    return graph


GRAPH = build_graph(df)



def dijkstra(
    graph: Dict[str, List[Tuple[str, float, float]]],
    start: str,
    end: str,
    cost_weight: float = 0.1
) -> Optional[Dict]:
    """
    Find optimal path minimizing:
        score = time + cost_weight * cost
    """
    pq = [(0.0, start, 0.0, 0.0, [start])]
    best_score = {}

    while pq:
        score, node, total_time, total_cost, path = heapq.heappop(pq)

        if node in best_score and best_score[node] <= score:
            continue

        best_score[node] = score

        if node == end:
            return {
                "path": path,
                "time": total_time,
                "cost": total_cost,
                "score": score
            }

        for next_node, time, cost in graph.get(node, []):
            new_time  = total_time + time
            new_cost  = total_cost + cost
            new_score = score + time + cost_weight * cost

            heapq.heappush(
                pq,
                (new_score, next_node, new_time, new_cost, path + [next_node])
            )

    return None



result = dijkstra(
    GRAPH,
    start=input("Enter start location: ").strip().lower(),
    end=input("Enter end location: ").strip().lower(),
    cost_weight=0.1
)

if result is None:
    raise ValueError("No path found")

path = result["path"]
print(result)



def plot_route(df: pd.DataFrame, path: List[str]) -> None:
    G = nx.DiGraph()

    for _, row in df.iterrows():
        G.add_edge(row["start"], row["end"])

    pos = nx.kamada_kawai_layout(G)

    plt.figure(figsize=(15, 7))

    node_colors = []
    for node in G.nodes():
        if node == path[0]:
            node_colors.append("green")
        elif node == path[-1]:
            node_colors.append("red")
        elif node in path:
            node_colors.append("lightgreen")
        else:
            node_colors.append("lightgray")

    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=1100)
    nx.draw_networkx_edges(G, pos, alpha=0.25)

    path_edges = list(zip(path[:-1], path[1:]))
    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=path_edges,
        width=3,
        edge_color="green"
    )

    nx.draw_networkx_labels(G, pos, font_size=9)
    plt.title(f"Optimal Route: {path[0]} → {path[-1]}")
    plt.axis("off")
    plt.show()


plot_route(df, path)
