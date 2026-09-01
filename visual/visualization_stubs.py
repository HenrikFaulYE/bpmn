"""
Visualization stubs for process map, cross-system sequence and data lineage.
Provide deterministic API contracts for UI to consume read models.
"""

def process_map_view(graph_read_model, params=None):
    return {"type": "process_map", "nodes": len(graph_read_model.get('nodes', []))}


def cross_system_sequence(events, window=None):
    return {"type": "cross_sequence", "span": len(events)}


def data_lineage_view(field_id, graph_read_model):
    # returns producer -> mappings -> consumers
    return {"field": field_id, "path": []}
