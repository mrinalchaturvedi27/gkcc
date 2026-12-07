"""High level computation graph builder"""
import json
from gkcc.ir.nodes import Node
class Graph:
    def __init__(self):
        self.id=0
        self.nodes=[]
        self.output=None

    def _create_node(self,op,inputs,attrs):
        node=Node(self.id,op,inputs,attrs)
        self.id+=1
        return node
    
    def input(self,name):
        node=self._create_node(op="input",inputs=[],attrs={"name":name})
        self.nodes.append(node)
        return node

    def validate_inputs(self,*inputs):
            for input_node in inputs:
                if input_node not in self.nodes:
                    raise ValueError("Inputs must belong to this graph")
    
    def matmul(self,leftnode,rightnode):
        self.validate_inputs(leftnode, rightnode)
        node=self._create_node(op="matmul",inputs=[leftnode,rightnode],attrs={})
        self.nodes.append(node)
        return node

    def add(self,leftnode,rightnode):
        self.validate_inputs(leftnode, rightnode)
        node=self._create_node(op="add",inputs=[leftnode,rightnode],attrs={})
        self.nodes.append(node)
        return node

    def relu(self,value):
        self.validate_inputs(value)
        node=self._create_node(op="relu",inputs=[value],attrs={})
        self.nodes.append(node)
        return node

    def set_output(self,node):
        if node not in self.nodes:
            raise ValueError("Output Nodes must belong to this graph")
        self.output=node

    def topological_order(self):
        if self.output is None:
            raise ValueError("Graph output has not been set")

        state = {}
        order = []

        def visit(node):
            node_state = state.get(node, 0)
            if node_state == 1:
                raise ValueError("Cycle detected in computation graph")
            if node_state == 2:
                return
            state[node] = 1
            for dependency in node.inputs:
                visit(dependency)
            state[node] = 2
            order.append(node)

        visit(self.output)
        return order

    def __str__(self):
        lines = []
        for node in self.topological_order():
            label = f"%{node.id}"
            if node.op == "input":
                expression = f"input({json.dumps(node.attrs['name'])})"
            else:
                arguments = ", ".join(
                    f"%{input_node.id}" for input_node in node.inputs
                )
                expression = f"{node.op}({arguments})"
            lines.append(f"{label} = {expression}")
        lines.append(f"return %{self.output.id}")
        return "\n".join(lines)







