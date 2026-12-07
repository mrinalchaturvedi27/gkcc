class Node:
    def __init__(self,node_id,op,inputs=None,attrs=None):
        self.id=node_id
        self.op=op
        self.inputs=list(inputs) if inputs is not None else []
        self.attrs=dict(attrs) if attrs is not None else {}


    




