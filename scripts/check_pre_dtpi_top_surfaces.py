"""Read native Part and instance surfaces from WAAM_DATABASE and export their neighbours."""
import csv
import hashlib
import json
import os
from collections import Counter, defaultdict
from pathlib import Path
from abaqus import openMdb
import assembly, mesh, part

MODEL = 'WAAM_2D_HEAT_PRE_DTPI'
TOL = 0.000003


def read_side(region):
    assert len(region.elements) == len(region.sides) == 1, region.name
    owner = region.elements[0]
    side = str(region.sides[0])
    index = ('FACE1', 'FACE2', 'FACE3', 'FACE4').index(side)
    nodes = owner.getNodes()
    return owner.label, index+1, (nodes[index].label, nodes[(index+1) % 4].label)


def inspect(db):
    assert list(db.models.keys()) == [MODEL] and not db.jobs.keys()
    model = db.models[MODEL]
    p, instance = model.parts['Plate_and_wall'], model.rootAssembly.instances['Workpiece']
    assert list(model.steps.keys()) == ['Initial'] and not model.loads.keys() and not model.interactions.keys()
    xy = {node.label: tuple(node.coordinates[:2]) for node in p.nodes}
    # Index every oriented edge of every element, including the base, by its shared node pair.
    owners = defaultdict(list)
    bounds = {}
    for e in p.elements:
        nodes = tuple(n.label for n in e.getNodes())
        assert len(set(nodes)) == 4
        heights = [xy[n][1] for n in nodes]
        bounds[e.label] = min(heights), max(heights)
        for k, a in enumerate(nodes):
            b = nodes[(k+1) % 4]
            owners[tuple(sorted((a,b)))].append((e.label, k+1, (a,b)))
    names = {'Surf-drop-top-%02d-%02d' % (i,j) for i in range(1,21) for j in range(1,83)}
    substrate_tops = ({'Surf-drop-top-00-%02d' % j for j in range(1,83)}
                      if os.environ.get('WAAM_CHECK_EXPOSED') == '1' else set())
    for obj in (p, instance):
        assert {k for k in obj.surfaces.keys() if k.lower().startswith('surf-drop-top-')} == names | substrate_tops
    cells = {}
    for name in sorted(names):
        key = name.replace('Surf-drop-top-', 'Set-drop-')
        region = p.sets[key]
        assert len(region.elements) == 1
        cells[region.elements[0].label] = key
    assert set(cells) == {e.label for e in p.sets['E_DEPOSIT_ALL'].elements} and len(cells) == 1640
    rows = []
    histogram = Counter()
    used_edges = set()
    for name in sorted(names):
        layer, col = map(int, name.split('-')[-2:])
        label, side, pair = read_side(p.surfaces[name])
        assert (label, side, pair) == read_side(instance.surfaces[name])
        assert cells[label] == name.replace('Surf-drop-top-', 'Set-drop-')
        low, high = bounds[label]
        edge = tuple(sorted(pair))
        assert edge not in used_edges and high > low
        used_edges.add(edge)
        left, right = sorted((xy[n] for n in pair))
        assert abs(left[0]-(23.5+2.5*(col-1))) <= TOL and abs(right[0]-(23.5+2.5*col)) <= TOL
        assert abs(high-(8+2.4*layer)) <= TOL and all(abs(y-high) <= TOL for x,y in (left,right))
        owners_here = owners[edge]
        assert (label,side,pair) in owners_here
        others = [record for record in owners_here if record[0] != label]
        above_name, above_label, above_side = '', '', ''
        if layer == 20:
            assert len(owners_here) == 1 and not others
        else:
            assert len(owners_here) == 2 and len(others) == 1
            above_label, opposite, reverse = others[0]
            assert reverse == pair[::-1] and bounds[above_label][0] == high < bounds[above_label][1]
            above_name = cells[above_label]
            assert above_name == 'Set-drop-%02d-%02d' % (layer+1,col)
            above_side = 'S%d' % opposite
        histogram['S%d'%side] += 1
        rows.append((cells[label], name, above_name, layer, col, label, 'S%d'%side,
                     pair[0], pair[1], left[0], right[0], high, above_label, above_side))
    assert len(used_edges) == 1640 and len([r for r in rows if r[2]]) == 1558
    return rows, dict(histogram)


def main():
    path = Path(os.environ['WAAM_DATABASE']).resolve()
    out = Path(os.environ['WAAM_EVIDENCE'])
    out.mkdir(parents=True, exist_ok=True)
    db = openMdb(str(path))
    try:
        rows, sides = inspect(db)
    finally:
        db.close()
    header = ('element_set','top_surface','above_element_set','layer','spatial_index','owner_element',
              'owner_side','oriented_node_1','oriented_node_2','x_left_mm','x_right_mm','y_top_mm',
              'above_element','above_bottom_side')
    mapping = out/'top_surface_mapping.csv'
    with mapping.open('w', newline='', encoding='ascii') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)
    summary = dict(model=MODEL, part='Plate_and_wall', checked_part_surfaces=len(rows),
                   checked_instance_surfaces=len(rows), unique_owner_top_edges=len(rows),
                   shared_edges_with_upper_element=1558, top_layer_without_upper_element=82,
                   actual_top_side_counts=sides, coordinate_tolerance_mm=TOL,
                   samples=[dict(zip(header,r)) for r in rows if r[0] in
                            ('Set-drop-01-09','Set-drop-02-09','Set-drop-20-09')],
                   mapping_sha256=hashlib.sha256(mapping.read_bytes()).hexdigest(),
                   closed_cae_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (out/'surface_audit.json').write_text(json.dumps(summary, indent=2, sort_keys=True)+'\n', encoding='ascii', newline='\n')


if __name__ == '__main__':
    main()
