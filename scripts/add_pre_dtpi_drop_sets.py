"""Add Set-drop-LL-BB to a V4 working copy in place (WAAM_DATABASE).

Run with Abaqus/CAE noGUI. All models and collisions are checked before the
first edit. A complete, matching database is closed without calling save().
"""
import os
from pathlib import Path
from abaqus import openMdb
import assembly, mesh, part

MODEL_NAMES = ('WAAM_2D_HEAT_PRE_DTPI', 'WAAM_2D_MECH_BC01_PRE_DTPI',
               'WAAM_2D_MECH_BC02_PRE_DTPI')
TOL_MM = 0.000003


def require(ok, message):
    if not ok:
        raise ValueError(message)


def spatial_members(p):
    """Classify actual rectangles from nodal coordinates, without label arithmetic."""
    mapping = {}
    substrate = set()
    for element in p.elements:
        points = sorted(tuple(n.coordinates[:2]) for n in element.getNodes())
        require(len(points) == 4, 'Expected four nodes on element %d' % element.label)
        if max(y for x, y in points) <= 8.0 + TOL_MM:
            substrate.add(element.label)
            continue
        x0 = min(x for x, y in points)
        y0 = min(y for x, y in points)
        col = round((x0 - 23.5) / 2.5) + 1
        layer = round((y0 - 8.0) / 2.4) + 1
        key = 'Set-drop-%02d-%02d' % (layer, col)
        require(1 <= col <= 82 and 1 <= layer <= 20, 'Out-of-range wall cell ' + key)
        x = 23.5 + (col - 1) * 2.5
        y = 8.0 + (layer - 1) * 2.4
        corners = [(x, y), (x, y + 2.4), (x + 2.5, y), (x + 2.5, y + 2.4)]
        require(all(abs(a - b) <= TOL_MM for pt, ref in zip(points, corners)
                    for a, b in zip(pt, ref)), 'Incorrect corners for ' + key)
        require(key not in mapping, 'Two wall cells at ' + key)
        mapping[key] = element.label
    require(len(mapping) == 1640 and len(substrate) == 344, 'Unexpected V4 coverage')
    require(substrate == {e.label for e in p.sets['E_BASE'].elements}, 'E_BASE mismatch')
    require(set(mapping.values()) == {e.label for e in p.sets['E_DEPOSIT_ALL'].elements},
            'E_DEPOSIT_ALL mismatch')
    return mapping


def pending_sets(p, mapping):
    pending = {}
    names = {name.lower(): name for name in p.sets.keys()}
    require(all(name in mapping for name in p.sets.keys() if name.lower().startswith('set-drop-')),
            'Unexpected existing Set-drop name or letter case')
    for name, label in mapping.items():
        if name.lower() not in names:
            pending[name] = label
            continue
        region = p.sets[name]
        require([e.label for e in region.elements] == [label] and
                {n.label for n in region.nodes} == {n.label for n in region.elements[0].getNodes()} and
                not any(len(getattr(region, k)) for k in ('faces', 'edges', 'cells', 'vertices')),
                'Conflicting existing set: ' + name)
    return pending


def main():
    db = openMdb(str(Path(os.environ['WAAM_DATABASE']).resolve()))
    try:
        require(set(db.models.keys()) == set(MODEL_NAMES), 'Unexpected models')
        plans = []
        reference = None
        for model_name in MODEL_NAMES:
            p = db.models[model_name].parts['Plate_and_wall']
            mapping = spatial_members(p)
            require(reference is None or reference == mapping, 'Models disagree on cell labels')
            reference = mapping
            plans.append((model_name, p, pending_sets(p, mapping)))
        for model_name, p, pending in plans:
            for name in sorted(pending):
                p.SetFromElementLabels(name=name, elementLabels=(pending[name],))
            print('%s: created %d, reused %d' % (model_name, len(pending), 1640-len(pending)))
        if any(pending for _, _, pending in plans):
            db.save()
    finally:
        db.close()


main()
