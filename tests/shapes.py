"""
tests/shapes.py
---------------
What the tests look at in a `FlatSheet` or in a list of topo primitives.
"""


def outer(flat):
    return flat.clusters[0].outer.segments


def kinds(segments):
    return [type(s).__name__ for s in segments]


def corners(segments):
    return [s.endpoints()[0] for s in segments]
