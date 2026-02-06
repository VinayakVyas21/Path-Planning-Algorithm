import os
import osmnx as ox
import networkx as nx
import matplotlib.pyplot as plt
import json
import time
import math
import random
from matplotlib.animation import FuncAnimation

# Configure osmnx settings (updated for newer versions)
# In newer versions, individual settings are set directly
ox.settings.use_cache = True
ox.settings.log_console = True

def download_and_process_map(place_name, output_folder="Plot_city_into_ghraph/City_Graph_Output"):
    """
    Download street network from OpenStreetMap for the specified place,
    visualize it, and export in multiple formats.
    
    Args:
        place_name (str): Name of the place in format 'City, State, Country'
        output_folder (str): Folder to save outputs
    """
    print(f"Downloading street network for {place_name}...")
    
    # Create output directory if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # Download the street network graph
    G = ox.graph_from_place(place_name, network_type='drive')
    
    # Plot the graph
    fig, ax = ox.plot_graph(G, figsize=(15, 15), node_size=30, node_color='blue', 
                           edge_color='gray', edge_linewidth=0.5, show=False)
    
    # Save the plot
    plt.title(f"Street Network of {place_name}")
    plt.tight_layout()
    plot_path = os.path.join(output_folder, f"{place_name.replace(', ', '_').replace(' ', '_')}_network.png")
    plt.savefig(plot_path, dpi=300)
    plt.close()
    
    print(f"Plot saved to {plot_path}")
    
    # Save as GraphML
    graphml_path = os.path.join(output_folder, f"{place_name.replace(', ', '_').replace(' ', '_')}.graphml")
    ox.save_graphml(G, graphml_path)
    print(f"GraphML saved to {graphml_path}")
    
    # Convert to NetworkX graph for JSON export (osmnx doesn't directly support JSON export)
    # Need to convert all data types to be JSON serializable
    G_nx = nx.DiGraph()
    
    # Add nodes with attributes
    for node, data in G.nodes(data=True):
        node_attrs = {}
        for key, value in data.items():
            # Convert non-serializable types to strings
            if isinstance(value, (int, float, str, bool)) or value is None:
                node_attrs[key] = value
            else:
                node_attrs[key] = str(value)
        G_nx.add_node(node, **node_attrs)
    
    # Add edges with attributes
    for u, v, data in G.edges(data=True):
        edge_attrs = {}
        for key, value in data.items():
            # Convert non-serializable types to strings
            if isinstance(value, (int, float, str, bool)) or value is None:
                edge_attrs[key] = value
            else:
                edge_attrs[key] = str(value)
        G_nx.add_edge(u, v, **edge_attrs)
    
    # Save as JSON using node_link_data format
    json_path = os.path.join(output_folder, f"{place_name.replace(', ', '_').replace(' ', '_')}.json")
    
    # Convert to node-link format and save as JSON
    data = nx.node_link_data(G_nx)
    with open(json_path, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"JSON saved to {json_path}")
    
    # Print some basic stats about the network
    print(f"\nNetwork Statistics:")
    print(f"Number of nodes: {len(G.nodes())}")
    print(f"Number of edges: {len(G.edges())}")
    
    return G

def get_nearest_node(G, point):
    """
    Find the nearest node in the graph to the given GPS coordinates.
    
    Args:
        G (networkx.Graph): The street network graph
        point (tuple): GPS coordinates as (latitude, longitude)
        
    Returns:
        int: Node ID of the nearest node
    """
    return ox.distance.nearest_nodes(G, point[1], point[0])

def find_shortest_path(G, start_point, end_point, algorithm='a_star'):
    """
    Find the shortest path between two GPS coordinates using specified algorithm.
    
    Args:
        G (networkx.Graph): The street network graph
        start_point (tuple): Starting GPS coordinates as (latitude, longitude)
        end_point (tuple): Ending GPS coordinates as (latitude, longitude)
        algorithm (str): Algorithm to use ('a_star', 'dijkstra', or 'bellman_ford')
        
    Returns:
        list: List of node IDs representing the shortest path
    """
    # Find nearest nodes to the GPS coordinates
    start_node = get_nearest_node(G, start_point)
    end_node = get_nearest_node(G, end_point)
    
    # Find shortest path using specified algorithm
    if algorithm == 'a_star':
        path = nx.astar_path(G, start_node, end_node, weight='length', heuristic=lambda u, v: haversine_distance(G.nodes[u]['y'], G.nodes[u]['x'], G.nodes[v]['y'], G.nodes[v]['x']))
    elif algorithm == 'dijkstra':
        path = nx.dijkstra_path(G, start_node, end_node, weight='length')
    elif algorithm == 'bellman_ford':
        path = nx.bellman_ford_path(G, start_node, end_node, weight='length')
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    
    return path

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees)
    """
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371000  # Radius of earth in meters
    return c * r

def plot_gps_coordinates(G, gps_points, routes=None, update_interval=1000):
    """
    Plot GPS coordinates on the city graph and optionally show routes.
    Updates in real-time if new coordinates are added.
    
    Args:
        G (networkx.Graph): The street network graph
        gps_points (dict): Dictionary with keys 'sos', 'drones', etc. and values as lists of (lat, lon) tuples
        routes (dict, optional): Dictionary with keys as route names and values as lists of (lat, lon) tuples
        update_interval (int): Update interval in milliseconds for real-time updates
    """
    # Create figure and axis
    fig, ax = ox.plot_graph(G, figsize=(15, 15), node_size=0, edge_linewidth=0.5, show=False)
    
    # Plot initial GPS points
    point_plots = {}
    for point_type, points in gps_points.items():
        if point_type == 'start':
            color = 'green'
            marker = 'o'
            size = 100
        elif point_type == 'end':
            color = 'red'
            marker = 'X'
            size = 100
        elif point_type == 'sos':
            color = 'red'
            marker = 'X'
            size = 100
        elif point_type == 'drones':
            color = 'green'
            marker = 'o'
            size = 50
        else:
            color = 'purple'
            marker = 's'
            size = 50
            
        # Convert GPS coordinates to plot coordinates
        x = [lon for lat, lon in points]
        y = [lat for lat, lon in points]
        
        # Plot points
        point_plots[point_type] = ax.scatter(x, y, c=color, s=size, marker=marker, zorder=3, label=point_type)
    
    # Plot initial routes if provided
    route_plots = {}
    if routes:
        for route_name, route_points in routes.items():
            # Convert route points to node IDs
            route_nodes = [get_nearest_node(G, point) for point in route_points]
            
            # Get path between consecutive nodes
            path_edges = []
            for i in range(len(route_nodes) - 1):
                try:
                    path = find_shortest_path(G, route_points[i], route_points[i+1])
                    # Add edges to path
                    for j in range(len(path) - 1):
                        path_edges.append((path[j], path[j+1]))
                except nx.NetworkXNoPath:
                    print(f"No path found for segment {i} in route {route_name}")
            
            # Plot route
            route_plots[route_name] = ox.plot_graph_routes(G, [path_edges], route_colors=['blue'], 
                                                         route_linewidth=2, route_alpha=0.7, ax=ax, show=False)
    
    # Add legend
    plt.legend()
    
    # Function to update plot with new GPS coordinates
    def update(frame):
        # This function would be called to update the plot with new GPS coordinates
        # In a real application, this would fetch new GPS data from a source
        # For demonstration, we'll just update with simulated data
        
        # Example: Update drone positions (in a real app, get this from a data source)
        if 'drones' in gps_points and len(gps_points['drones']) > 0:
            # Simulate drone movement
            for i in range(len(gps_points['drones'])):
                lat, lon = gps_points['drones'][i]
                # Add small random movement
                lat += (random.random() - 0.5) * 0.0001  # Changed from math.random()
                lon += (random.random() - 0.5) * 0.0001  # Changed from math.random()
                gps_points['drones'][i] = (lat, lon)
            
            # Update drone plot
            x = [lon for lat, lon in gps_points['drones']]
            y = [lat for lat, lon in gps_points['drones']]
            point_plots['drones'].set_offsets(list(zip(x, y)))
        
        # Return all artists that need to be redrawn
        return list(point_plots.values())
    
    # Create animation for real-time updates
    ani = FuncAnimation(fig, update, interval=update_interval, blit=True)
    
    # Store animation in a variable to prevent garbage collection
    plt._animation = ani  # This prevents the animation from being garbage collected
    
    plt.title("Real-time GPS Tracking")
    plt.tight_layout()
    plt.show()
    
    return fig, ax, ani

def main():
    # Install required packages if not already installed
    try:
        import osmnx
        import networkx
        import matplotlib
    except ImportError:
        print("Installing required packages...")
        import subprocess
        subprocess.check_call(["pip", "install", "osmnx", "networkx", "matplotlib"])
        print("Packages installed successfully!")
    
    # Example city
    place_name = "Jodhpur, Rajasthan, India"
    
    # Ask user if they want to use a different city
    user_input = input(f"Default city is '{place_name}'. Enter a different city (format: City, State, Country) or press Enter to continue: ")
    
    if user_input.strip():
        place_name = user_input.strip()
    
    # Process the map
    G = download_and_process_map(place_name)
    
    # Manual input for coordinates
    print("\nEnter coordinates for Jodhpur city (latitude, longitude)")
    print("Example coordinates for Jodhpur:")
    print("- Mehrangarh Fort: 26.2983, 73.0193")
    print("- Umaid Bhawan Palace: 26.2800, 73.0432")
    print("- Jaswant Thada: 26.3026, 73.0184")
    print("- Mandore Gardens: 26.3492, 73.0389")
    print("- Ghanta Ghar (Clock Tower): 26.2967, 73.0351")
    
    # Get starting point
    while True:
        try:
            start_lat = float(input("\nEnter starting point latitude: "))
            start_lon = float(input("Enter starting point longitude: "))
            start_point = (start_lat, start_lon)
            break
        except ValueError:
            print("Invalid input. Please enter valid numbers.")
    
    # Get ending point
    while True:
        try:
            end_lat = float(input("\nEnter ending point latitude: "))
            end_lon = float(input("Enter ending point longitude: "))
            end_point = (end_lat, end_lon)
            break
        except ValueError:
            print("Invalid input. Please enter valid numbers.")
    
    # Create GPS points dictionary
    gps_points = {
        'start': [start_point],
        'end': [end_point]
    }
    
    # Calculate route from start to end
    routes = {}
    try:
        # Find shortest path using A* algorithm
        path = find_shortest_path(G, start_point, end_point)
        
        # Convert path nodes to GPS coordinates
        route_coords = [(G.nodes[node]['y'], G.nodes[node]['x']) for node in path]
        routes['start_to_end'] = route_coords
        
        # Calculate distance
        distance = 0
        for i in range(len(path) - 1):
            u, v = path[i], path[i+1]
            # Get the length of this edge
            if 'length' in G.edges[u, v]:
                distance += G.edges[u, v]['length']
        
        print(f"\nRoute found! Distance: {distance:.2f} meters ({distance/1000:.2f} km)")
        
    except Exception as e:
        print(f"Error calculating route: {e}")
    
    # Plot GPS coordinates and route
    print("\nPlotting coordinates and route...")
    plot_gps_coordinates(G, gps_points, routes)
    
    print("\nProcessing complete!")
    print(f"Files have been saved in the 'output' folder.")

if __name__ == "__main__":
    main()