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


def wall_tops(p):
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
    return expected


def match_edge(element, axis, position, low, high):
    """Return the local side whose actual endpoints span the requested interval."""
    nodes = element.getNodes()
    if len(nodes) != 4 or str(element.type) != 'DC2D4':
        raise ValueError('Expected a DC2D4 element')
    for index, node in enumerate(nodes):
        endpoints = (node.coordinates, nodes[(index+1) % 4].coordinates)
        if all(abs(pt[axis]-position) <= TOL for pt in endpoints):
            a, b = sorted(pt[1-axis] for pt in endpoints)
            if abs(a-low) <= TOL and abs(b-high) <= TOL:
                return index+1
    return None


def additional_edges(p):
    expected = {}
    for el in p.sets['E_BASE'].elements:
        xs = [node.coordinates[0] for node in el.getNodes()]
        col = 1 + round((min(xs)-23.5)/2.5)
        if 1 <= col <= 82:
            side = match_edge(el, 1, 8., 23.5+2.5*(col-1), 23.5+2.5*col)
            if side is not None:
                key = 'Surf-drop-top-00-%02d' % col
                if key in expected:
                    raise ValueError('Duplicate substrate owner for ' + key)
                expected[key] = (el.label, side)
    if len(expected) != 82:
        raise ValueError('Incomplete substrate upper surface')
    for layer in range(1, 21):
        for end, col, x in [('left', 1, 23.5), ('right', 82, 228.5)]:
            suffix = '%02d-%02d' % (layer, col)
            elements = p.sets['Set-drop-' + suffix].elements
            if len(elements) != 1:
                raise ValueError('Expected one wall element for ' + suffix)
            el = elements[0]
            side = match_edge(el, 0, x, 8+2.4*(layer-1), 8+2.4*layer)
            if side is None:
                raise ValueError('Missing wall end edge for ' + suffix)
            expected['Surf-drop-' + end + '-' + suffix] = (el.label, side)
    return expected


def substrate_exterior(p):
    # The aggregate surfaces give the owner. Locate its side again from the
    # actual endpoints, then number the edges in increasing global X or Y.
    expected = {}
    base = {el.label for el in p.sets['E_BASE'].elements}
    families = [('bottom',1,0.,86), ('left',0,0.,4), ('right',0,252.,4),
                ('top-left',1,8.,2), ('top-right',1,8.,2)]
    for family,axis,position,count in families:
        aggregate = p.surfaces['S_BASE_'+family.upper().replace('-','_')]
        segments = []
        for el in aggregate.elements:
            coords = [node.coordinates[1-axis] for node in el.getNodes()]
            low, high = min(coords), max(coords)
            side = match_edge(el,axis,position,low,high)
            if el.label not in base or side is None:
                raise ValueError('Invalid substrate exterior owner in ' + family)
            segments.append((low,high,el.label,side))
        if len(segments) != count or len({row[0] for row in segments}) != count:
            raise ValueError('Ambiguous substrate segments in ' + family)
        for index,(_,_,label,side) in enumerate(sorted(segments),1):
            expected['Surf-base-%s-%02d' % (family,index)] = (label,side)
    return expected


def add_surfaces(p, expected):
    available = {k.lower(): k for k in p.surfaces.keys()}
    known = {key for key in expected if key.lower() in available}
    for key in known:
        if available[key.lower()] != key:
            raise ValueError('Conflicting surface name case for ' + key)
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
    p = model.parts['Plate_and_wall']
    family = os.environ.get('WAAM_SURFACE_FAMILY', 'wall_top')
    expected = {'wall_top': wall_tops, 'additional': additional_edges,
                'substrate_exterior': substrate_exterior}[family](p)
    if family == 'substrate_exterior':
        reserved_base = {k for k in p.surfaces.keys() if k.lower().startswith('surf-base-')}
        if reserved_base - expected.keys():
            raise ValueError('Unexpected substrate surface names')
    allowed = {PREFIX + '%02d-%02d' % (i,j) for i in range(21) for j in range(1,83)}
    allowed.update('Surf-drop-%s-%02d-%02d' % (end,i,j) for i in range(1,21)
                   for end,j in [('left',1),('right',82)])
    reserved = {k for k in p.surfaces.keys() if k.lower().startswith(
                ('surf-drop-top-', 'surf-drop-left-', 'surf-drop-right-'))}
    if reserved - allowed:
        raise ValueError('Unexpected thermal surface names: ' + str(sorted(reserved-allowed)))
    created, reused = add_surfaces(p, expected)
    if created:
        model.rootAssembly.regenerate()
        db.save()
    print('Thermal %s surfaces: %d created, %d reused' % (family, created, reused))
finally:
    db.close()
