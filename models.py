class Node:
    def __init__(self, id, x, support_type):
        self.id = id
        self.x = x
        self.support_type = support_type
        self.theta = 0.0

class Load:
    def __init__(self, type, magnitude, location=None):
        self.type = type
        self.magnitude = magnitude
        self.location = location

class Span:
    def __init__(self, id, start_node, end_node, E, I):
        self.id = id
        self.start_node = start_node
        self.end_node = end_node
        self.E = E
        self.I = I
        self.length = abs(end_node.x - start_node.x)
        self.loads = []

class Beam:
    def __init__(self, nodes=None, spans=None):
        self.nodes = nodes if nodes else []
        self.spans = spans if spans else []
        self._node_id_counter = 0
        self._span_id_counter = 0

    def add_node(self, x, support_type):
        node = Node(self._node_id_counter, x, support_type)
        self.nodes.append(node)
        self._node_id_counter += 1
        return node

    def add_span(self, start_node_idx, end_node_idx, E, I):
        start_node = self.nodes[start_node_idx]
        end_node = self.nodes[end_node_idx]
        span = Span(self._span_id_counter, start_node, end_node, E, I)
        self.spans.append(span)
        self._span_id_counter += 1
        return span

    def add_load_to_span(self, span_idx, type, magnitude, location=None):
        span = self.spans[span_idx]
        load = Load(type, magnitude, location)
        span.loads.append(load)
