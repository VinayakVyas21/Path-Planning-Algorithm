import json
import math
import heapq
import matplotlib.pyplot as plt


def load_graph(json_file):
    with open(json_file, 'r') as f:
        data = json.load(f)

    graph = {}

    for node in data['nodes']:
        node_id = str(node['id'])
        graph[node_id] = {
            'x': node['x'],
            'y': node['y'],
            'neighbors': {}
        }

    edge_key = 'links' if 'links' in data else 'edges'
    if edge_key in data:
        for edge in data[edge_key]:
            source = str(edge['source'])
            target = str(edge['target'])

            if source not in graph or target not in graph:
                print(f"Warning: Skipping edge with missing node: {source} -> {target}")
                continue

            weight = edge.get('weight', euclidean_distance(
                (graph[source]['x'], graph[source]['y']),
                (graph[target]['x'], graph[target]['y'])
            ))

            graph[source]['neighbors'][target] = weight
            if not data.get('directed', False):
                graph[target]['neighbors'][source] = weight

    return graph


def euclidean_distance(point1, point2):
    return math.sqrt((point1[0] - point2[0]) ** 2 + (point1[1] - point2[1]) ** 2)


def a_star(graph, start_node, goal_node):
    coordinates = {node: (data['x'], data['y']) for node, data in graph.items()}
    open_set = [(0, start_node)]
    came_from = {}

    g_score = {node: float('inf') for node in graph}
    g_score[start_node] = 0

    f_score = {node: float('inf') for node in graph}
    f_score[start_node] = euclidean_distance(coordinates[start_node], coordinates[goal_node])

    open_set_hash = {start_node}

    while open_set:
        _, current_node = heapq.heappop(open_set)
        open_set_hash.remove(current_node)

        if current_node == goal_node:
            path = []
            while current_node in came_from:
                path.append(current_node)
                current_node = came_from[current_node]
            path.append(start_node)
            path.reverse()
            return path, g_score[goal_node]

        for neighbor, weight in graph[current_node]['neighbors'].items():
            tentative_g_score = g_score[current_node] + weight
            if tentative_g_score < g_score[neighbor]:
                came_from[neighbor] = current_node
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + euclidean_distance(coordinates[neighbor], coordinates[goal_node])
                if neighbor not in open_set_hash:
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))
                    open_set_hash.add(neighbor)

    return None, float('inf')


def visualize_graph(graph, drone_node, sos_node, path=None):
    plt.figure(figsize=(12, 10))

    for node, data in graph.items():
        x1, y1 = data['x'], data['y']
        for neighbor in data['neighbors']:
            if neighbor in graph:
                x2, y2 = graph[neighbor]['x'], graph[neighbor]['y']
                plt.plot([x1, x2], [y1, y2], 'gray', alpha=0.5)

    x_coords = [data['x'] for data in graph.values()]
    y_coords = [data['y'] for data in graph.values()]
    plt.scatter(x_coords, y_coords, c='lightgray', s=100, zorder=5)

    if path:
        path_x = [graph[node]['x'] for node in path]
        path_y = [graph[node]['y'] for node in path]
        plt.plot(path_x, path_y, 'g-', linewidth=3, zorder=10)

    plt.scatter(graph[drone_node]['x'], graph[drone_node]['y'], c='blue', s=200, label='Drone', zorder=15)
    plt.scatter(graph[sos_node]['x'], graph[sos_node]['y'], c='red', s=200, label='SOS', zorder=15)

    for node, data in graph.items():
        plt.annotate(node, (data['x'], data['y']), fontsize=8,
                     ha='center', va='center',
                     bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="gray", alpha=0.7))

    plt.title('City Graph with Shortest Path from Drone to SOS')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.axis('equal')
    plt.tight_layout()
    plt.savefig('city_path.png')
    plt.show()


def find_closest_node(graph, coordinates, threshold=0.01):
    closest_node = None
    min_distance = float('inf')

    for node, data in graph.items():
        dist = euclidean_distance(coordinates, (data['x'], data['y']))
        if dist < min_distance:
            min_distance = dist
            closest_node = node

    if min_distance > threshold:
        print(f"⚠️ Warning: Closest node is {min_distance:.4f} units away from input coordinates. Possible mismatch.")

    return closest_node


def format_coord_for_filename(value):
    return str(round(value, 7)).replace('.', '_')


def main():
    json_file = "C:\RealWorld_Pathfinding\Plot_city_into_ghraph\City_Graph_Output\Jodhpur_Rajasthan_India.json"

    try:
        graph = load_graph(json_file)
        print(f"✅ Loaded graph with {len(graph)} nodes.")
    except Exception as e:
        print(f"❌ Error loading graph: {e}")
        return

    # 📍 Fixed Drone Coordinates (MBM University)
    drone_coords = (73.035209, 26.2678839)  # (longitude, latitude)

    # 🛑 Custom SOS Coordinates (User input)
    try:
        print("\n🔻 Enter SOS Coordinates:")
        sos_lat = float(input("Latitude (Y): "))
        sos_lon = float(input("Longitude (X): "))
        sos_coords = (sos_lon, sos_lat)  # (x, y)
    except ValueError:
        print("❌ Invalid coordinates. Please enter valid numbers.")
        return

    # 🧭 Find closest nodes
    drone_node = find_closest_node(graph, drone_coords)
    sos_node = find_closest_node(graph, sos_coords)

    print(f"\n📍 Closest node to Drone: {drone_node} @ {graph[drone_node]}")
    print(f"📍 Closest node to SOS: {sos_node} @ {graph[sos_node]}")

    # 🚀 Find shortest path
    path, total_cost = a_star(graph, drone_node, sos_node)

    if path:
        print(f"\n✅ Shortest path found (Cost: {total_cost:.2f})")
        print("🧭 Path:", " → ".join(path))

        # 📊 Visualize
        visualize_graph(graph, drone_node, sos_node, path)

        # 📦 Save path as JSON with dynamic filename
        path_coords = [{"x": graph[node]["x"], "y": graph[node]["y"]} for node in path]
        path_data = {
            "path": path_coords,
            "total_distance": round(total_cost, 4)
        }

        sos_lat_str = format_coord_for_filename(sos_lat)
        sos_lon_str = format_coord_for_filename(sos_lon)
        filename = f"drone_path_{sos_lat_str}_{sos_lon_str}.json"
        output_path = f"D:/VAJRA/Scripts/Path_finding/{filename}"

        try:
            with open(output_path, "w") as outfile:
                json.dump(path_data, outfile, indent=2)
            print(f"\n📤 Path saved to '{output_path}' for simulation.")
        except Exception as e:
            print(f"❌ Error saving file: {e}")

    else:
        print("\n❌ No path found between the specified nodes.")


if __name__ == "__main__":
    main()
