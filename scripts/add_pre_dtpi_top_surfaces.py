"""Create owner-specific thermal Part surfaces in WAAM_DATABASE using Abaqus/CAE."""
import os
from pathlib import Path
from abaqus import openMdb
import assembly, mesh, part

HEAT = 'WAAM_2D_HEAT_PRE_DTPI'
PREFIX = 'Surf-drop-top-'
TOL = 0.000003


def top_side(element):
    nodes = element.getNodes()
    if len(nodes) != 4 or str(element.type) != 'DC2D4':
        raise ValueError('Expected a four-node thermal quadrilateral')
    top = max(n.coordinates[1] for n in nodes)
    matches = []
    for j, first in enumerate(nodes):
        second = nodes[(j+1) % 4]
        if all(abs(n.coordinates[1]-top) <= TOL for n in (first, second)):
            if abs(abs(first.coordinates[0]-second.coordinates[0])-2.5) > TOL:
                raise ValueError('Unexpected top width for element %d' % element.label)
            matches.append(j+1)
    if len(matches) != 1:
        raise ValueError('Ambiguous top edge for element %d' % element.label)
    return matches[0]


def add_surfaces(p):
    expected = {}
    for i in range(1, 21):
        for j in range(1, 83):
            suffix = '%02d-%02d' % (i, j)
            elements = p.sets['Set-drop-' + suffix].elements
            if len(elements) != 1:
                raise ValueError('Expected a singleton: ' + suffix)
            el = elements[0]
            expected[PREFIX + suffix] = (el.label, top_side(el))
    if {v[0] for v in expected.values()} != {e.label for e in p.sets['E_DEPOSIT_ALL'].elements}:
        raise ValueError('Incomplete wall partition')
    known = {k for k in p.surfaces.keys() if k.lower().startswith(PREFIX.lower())}
    if not known <= expected.keys():
        raise ValueError('Unexpected name or case in thermal top surfaces')
    for key in known:
        surface = p.surfaces[key]
        label, side = expected[key]
        if ([e.label for e in surface.elements] != [label] or
                [str(s) for s in surface.sides] != ['FACE%d' % side]):
            raise ValueError('Conflicting existing owner/side for ' + key)
    for key in sorted(expected.keys() - known):
        label, side = expected[key]
        sequence = p.elements.sequenceFromLabels(labels=(label,))
        p.Surface(name=key, **{'face%dElements' % side: sequence})
    return len(expected)-len(known), len(known)


db = openMdb(str(Path(os.environ['WAAM_DATABASE']).resolve()))
try:
    if list(db.models.keys()) != [HEAT] or list(db.models[HEAT].steps.keys()) != ['Initial'] or db.jobs.keys():
        raise ValueError('Expected the single thermal Initial-only archive')
    model = db.models[HEAT]
    created, reused = add_surfaces(model.parts['Plate_and_wall'])
    if created:
        model.rootAssembly.regenerate()
        db.save()
    print('Thermal top surfaces: %d created, %d reused' % (created, reused))
finally:
    db.close()
