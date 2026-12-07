"""Tests for computation graph construction."""

from gkcc.frontend.graph import Graph
from gkcc.ir.nodes import Node


def test_node_stores_operation_inputs_and_attributes():
    input_node = Node(0, "input")
    attrs = {"axis": 1}
    node = Node(1, "relu", inputs=[input_node], attrs=attrs)

    assert node.op == "relu"
    assert node.inputs == [input_node]
    assert node.attrs == attrs
    assert node.attrs is not attrs
    assert node.id != input_node.id


def test_node_ids_are_local_to_each_graph():
    first_graph = Graph()
    second_graph = Graph()

    assert first_graph.input("X").id == 0
    assert second_graph.input("A").id == 0


def test_topological_order_visits_dependencies_first():
    graph = Graph()
    x = graph.input("X")
    w = graph.input("W")
    a = graph.matmul(x, w)
    b = graph.input("b")
    z = graph.add(a, b)
    y = graph.relu(z)
    graph.input("unused")
    graph.set_output(y)

    order = graph.topological_order()

    assert order == [x, w, a, b, z, y]


def test_topological_order_visits_shared_node_once():
    graph = Graph()
    x = graph.input("X")
    w = graph.input("W")
    a = graph.matmul(x, w)
    z = graph.add(a, a)
    y = graph.relu(z)
    graph.set_output(y)

    order = graph.topological_order()

    assert order == [x, w, a, z, y]


def test_topological_order_detects_cycle_reachable_from_output():
    graph = Graph()
    input_node = graph.input("input")
    output = graph.relu(input_node)
    output.inputs.append(output)
    graph.set_output(output)

    try:
        graph.topological_order()
    except ValueError as error:
        assert str(error) == "Cycle detected in computation graph"
    else:
        raise AssertionError("Expected a cycle to be detected")


def test_topological_order_ignores_unreachable_cycle():
    graph = Graph()
    output = graph.input("output")
    cyclic = graph.input("cyclic")
    cyclic.inputs.append(cyclic)
    graph.set_output(output)

    assert graph.topological_order() == [output]


def test_ir_prints_reachable_nodes_in_topological_order():
    graph = Graph()
    x = graph.input("X")
    w = graph.input("W")
    matmul = graph.matmul(x, w)
    graph.add(x, w)
    output = graph.relu(matmul)
    late_input = graph.input("late")
    matmul.inputs = [late_input, w]
    graph.set_output(output)

    assert str(graph).splitlines() == [
        '%5 = input("late")',
        '%1 = input("W")',
        "%2 = matmul(%5, %1)",
        "%4 = relu(%2)",
        "return %4",
    ]
