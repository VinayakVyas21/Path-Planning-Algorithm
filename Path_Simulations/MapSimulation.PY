import json
import folium

# Load your shortest path JSON file
with open('D:\V.A.J.R.A\Path_Planing\drone_path_26_2910971_73_0128487.json', 'r') as f:
    data = json.load(f)

# Convert path points to (lat, lon) tuples
path = [(point['y'], point['x']) for point in data['path']]  # (lat, lon)

# Initialize map centered at the first point
m = folium.Map(location=path[0], zoom_start=15)

# Add the path as a polyline
folium.PolyLine(path, color='blue', weight=5, tooltip=f"Shortest Path ({data['total_distance']} km)").add_to(m)

# Add start and end markers
folium.Marker(path[0], popup='Start', icon=folium.Icon(color='green')).add_to(m)
folium.Marker(path[-1], popup='End', icon=folium.Icon(color='red')).add_to(m)

# Optionally, add small markers for each point
for idx, coord in enumerate(path):
    folium.CircleMarker(
        location=coord,
        radius=2,
        color='black',
        fill=True,
        fill_color='black',
        fill_opacity=0.7,
        popup=f"Point {idx + 1}"
    ).add_to(m)

# Save to HTML
m.save("shortest_path_simulation.html")
print("✅ Path simulation saved as 'shortest_path_simulation.html'")
