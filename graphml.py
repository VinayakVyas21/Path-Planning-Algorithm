import networkx as nx

G = nx.read_graphml("C:\RealWorld_Pathfinding\Plot_city_into_ghraph\City_Graph_Output\Jodhpur_Rajasthan_India.graphml")

print("Nodes:", len(G.nodes()))
print("Edges:", len(G.edges()))

# Print sample edge
print(next(iter(G.edges(data=True))))
