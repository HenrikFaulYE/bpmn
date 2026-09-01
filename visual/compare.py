"""
Compare two snapshot manifests and produce a simple overlay summary.
"""
import json


def compare_snapshots(left_path: str, right_path: str) -> dict:
    try:
        with open(left_path,'r',encoding='utf-8') as f: left = json.load(f)
        with open(right_path,'r',encoding='utf-8') as f: right = json.load(f)
    except Exception:
        return {'error':'cannot_load'}
    left_objs = {o.get('relative_uri') for o in left.get('objects',[])}
    right_objs = {o.get('relative_uri') for o in right.get('objects',[])}
    added = list(right_objs - left_objs)
    removed = list(left_objs - right_objs)
    return {'added': added, 'removed': removed}
