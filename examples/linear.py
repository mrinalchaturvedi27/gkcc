"""Example linear model using GKCC."""
from gkcc.frontend.graph import Graph

graph=Graph()
X=graph.input("X")
W=graph.input("W")
a=graph.matmul(X,W)
b=graph.input("b")
z=graph.add(a,b)
Y=graph.relu(z)
graph.set_output(Y)

print("GKCC — Computation Graph")
print()
print(graph)
print()
print(f"Total nodes: {len(graph.nodes)}")
      