"""
Read-model exporter: produce JSON read models for Overview, Process Explorer and Field Lineage from graph DB.
"""
from graph.sqlite_adapter import SQLiteGraphAdapter
import json


def export_overview(graph_db_path: str = './graph.db') -> dict:
    g = SQLiteGraphAdapter(graph_db_path)
    # count node types
    cur = g.conn.execute("SELECT type, COUNT(1) FROM nodes GROUP BY type")
    counts = {r[0]: r[1] for r in cur.fetchall()}
    return {'counts': counts}


def export_process_explorer(graph_db_path: str = './graph.db') -> dict:
    g = SQLiteGraphAdapter(graph_db_path)
    # naive: return all process nodes and their immediate edges
    cur = g.conn.execute("SELECT id,props FROM nodes WHERE type='process'")
    procs = []
    for r in cur.fetchall():
        pid = r[0]
        props = json.loads(r[1] or '{}')
        edges = g.find_edges(pid, direction='out')
        procs.append({'id': pid, 'props': props, 'edges': edges})
    return {'processes': procs}


def export_field_lineage(field_node_id: str, graph_db_path: str = './graph.db') -> dict:
    g = SQLiteGraphAdapter(graph_db_path)
    upstream = g.upstream(field_node_id, max_hops=5)
    downstream = g.downstream(field_node_id, max_hops=5)
    evidence = g.evidence_for_node(field_node_id)
    return {'field': field_node_id, 'upstream': upstream, 'downstream': downstream, 'evidence': evidence}


if __name__ == '__main__':
    print(json.dumps(export_overview(), indent=2))
