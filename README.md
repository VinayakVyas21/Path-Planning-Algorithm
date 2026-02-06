# Real-World Pathfinding

This repository contains tools and simulations for real-world pathfinding, focusing on converting city data into graph structures and simulating shortest path algorithms.

## Project Structure

- `Path_Simulations/`: Contains simulation files, including `MapSimulation.PY` and `shortest_path_simulation.html`.
- `Plot_city_into_ghraph/`: Scripts for converting city data into graph formats. Includes `City_into_Graph.py` and output in `City_Graph_Output/`.
- `city_path_finder.py`: Main script for finding paths.
- `graphml.py`: Utility script, likely for handling GraphML file formats.
- `requirements.txt`: Lists project dependencies.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/RealWorld_Pathfinding.git
   cd RealWorld_Pathfinding
   ```

2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv pathplanning_venv
   .\pathplanning_venv\Scripts\activate
   ```

3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Converting City Data to Graph

To convert city data into a graph, run the `City_into_Graph.py` script:

```bash
python Plot_city_into_ghraph/City_into_Graph.py
```

### Running Path Simulations

To run pathfinding simulations, you can use `MapSimulation.PY` or open `shortest_path_simulation.html` in your browser.

```bash
python Path_Simulations/MapSimulation.PY
```

### Finding Paths

Use `city_path_finder.py` to find paths:

```bash
python city_path_finder.py
```

Further instructions and specific arguments for each script can be found within the respective files.