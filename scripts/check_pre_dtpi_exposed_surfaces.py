"""Audit the 122 exposed surfaces against actual edge incidence and a RUN-006 snapshot."""
import csv
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from builtins import sum
from pathlib import Path

from abaqus import openMdb
import assembly, interaction, load, mesh, part, step
# noGUI may leave the entry script's directory off sys.path.
sys.path.insert(0, os.environ['WAAM_SCRIPTS'])
from check_pre_dtpi_top_surfaces import MODEL, TOL, read_side


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(',', ':')).encode('ascii')
    return hashlib.sha256(data).hexdigest()


def locations():
    for col in range(1, 83):
        yield 'top', 0, col
    for layer in range(1, 21):
        yield 'left', layer, 1
        yield 'right', layer, 82


def surface_name(end, layer, col):
    return 'Surf-drop-%s-%02d-%02d' % (end, layer, col)


def original_regions(obj, additions, original_count=1670):
    surfaces = {}
    for name, region in obj.surfaces.items():
        if name in additions:
            continue
        assert len(region.elements) == len(region.sides)
        surfaces[name] = sorted((el.label, str(side)) for el,side in zip(region.elements,region.sides))
    sets = {}
    for name, region in obj.sets.items():
        sets[name] = [sorted(getattr(member, attr) for member in getattr(region, group))
                      for group,attr in [('elements','label'),('nodes','label'),('faces','index'),
                                         ('edges','index'),('vertices','index'),('cells','index')]]
    assert len(surfaces) == original_count and len(sets) == 3315
    return dict(surfaces=len(surfaces), surfaces_sha256=digest(surfaces),
                sets=len(sets), sets_sha256=digest(sets))


def coordinates_match(pair, expected):
    actual = sorted(pair)
    return all(abs(a-b) <= TOL for pt,target in zip(actual,sorted(expected))
               for a,b in zip(pt,target))


def inspect(part, instance):
    xy = {node.label: tuple(node.coordinates[:2]) for node in part.nodes}
    assert len(xy) == 2095 and len(part.elements) == 1984
    owners = defaultdict(list)
    for el in part.elements:
        nodes = [node.label for node in el.getNodes()]
        assert len(nodes) == 4 and str(el.type) == 'DC2D4'
        for index, first in enumerate(nodes):
            pair = (first, nodes[(index+1) % 4])
            owners[tuple(sorted(pair))].append((el.label, index+1, pair))
    base = {el.label for el in part.sets['E_BASE'].elements}
    wall = {el.label for el in part.sets['E_DEPOSIT_ALL'].elements}
    rows = []
    used = set()
    for end,layer,col in locations():
        name = surface_name(end,layer,col)
        label,side,pair = read_side(part.surfaces[name])
        assert read_side(instance.surfaces[name]) == (label,side,pair)
        x = 23.5 + (col-1)*2.5
        y = 8.0 + layer*2.4
        first,second = (xy[node] for node in pair)
        key = tuple(sorted(pair))
        assert key not in used and (label,side,pair) in owners[key], name
        used.add(key)
        cover = ''
        upper_label = upper_side = ''
        if layer == 0:
            region = 'E_BASE'
            target = [(x,8.),(x+2.5,8.)]
            assert label in base and label not in wall and len(owners[key]) == 2
            cover = 'Set-drop-01-%02d' % col
            above = part.sets[cover].elements
            assert len(above) == 1 and above[0].label in wall
            heights = [node.coordinates[1] for node in above[0].getNodes()]
            assert abs(min(heights)-8.) <= TOL and max(heights) > 8.
            upper_label = above[0].label
            neighbour = [record for record in owners[key] if record[0] == upper_label]
            assert len(neighbour) == 1 and neighbour[0][2] == pair[::-1]
            upper_side = 'S%d' % neighbour[0][1]
            rule = 'candidate_initially_until_cover_activates'
        else:
            region = 'Set-drop-%02d-%02d' % (layer,col)
            assert [el.label for el in part.sets[region].elements] == [label]
            assert label in wall and len(owners[key]) == 1
            x = 23.5 if end == 'left' else 228.5
            target = [(x,y-2.4),(x,y)]
            rule = 'candidate_after_owner_activates_unless_covered'
        assert coordinates_match((first,second),target), name
        rows.append(dict(surface=name,owner_region=region,owner_label=label,local_side='S%d'%side,
                         node_1=pair[0],x1_mm=first[0],y1_mm=first[1],
                         node_2=pair[1],x2_mm=second[0],y2_mm=second[1],
                         covering_set=cover,cover_label=upper_label,cover_side=upper_side,
                         exposure_rule=rule))
    assert len(used) == 122
    return rows


def main():
    path = Path(os.environ['WAAM_DATABASE'])
    out = Path(os.environ['WAAM_EVIDENCE'])
    out.mkdir(parents=True, exist_ok=True)
    mode = os.environ['WAAM_AUDIT_MODE']
    assert mode in ('baseline','final')
    additions = {surface_name(*args) for args in locations()}
    db = openMdb(str(path))
    try:
        assert list(db.models.keys()) == [MODEL] and not db.jobs.keys()
        model = db.models[MODEL]
        assert list(model.steps.keys()) == ['Initial']
        assert not any(len(getattr(model,k)) for k in
                       ('loads','interactions','predefinedFields','boundaryConditions','constraints'))
        p = model.parts['Plate_and_wall']
        inst = model.rootAssembly.instances['Workpiece']
        snapshot = {}
        for key,obj in [('part',p),('instance',inst)]:
            assert set(obj.surfaces.keys()) & additions == (additions if mode=='final' else set())
            snapshot[key] = original_regions(obj, additions)
        if mode == 'baseline':
            (out/'original_regions.json').write_text(json.dumps(snapshot,sort_keys=True,indent=2)+'\n')
            return
        assert snapshot == json.loads(Path(os.environ['WAAM_REGION_BASELINE']).read_bytes())
        rows = inspect(p, inst)
        counts = Counter(row['surface'].split('-')[2] for row in rows)
        assert counts == {'top':82,'left':20,'right':20}
        assert len(p.surfaces) == len(inst.surfaces) == 1792
        act = sum(1 for key in p.sets.keys() if key.startswith('ACT_'))
        drop = sum(1 for key in p.sets.keys() if key.startswith('Set-drop-'))
        assert act == drop == 1640
        result = dict(model=MODEL,part=p.name,instance=inst.name,total_surfaces=len(p.surfaces),
                      new_counts=dict(counts),new_surfaces=len(rows),original_regions=snapshot,
                      nodes=len(p.nodes),elements=len(p.elements),act_sets=act,set_drop_sets=drop,
                      steps=list(model.steps.keys()),jobs=list(db.jobs.keys()),coordinate_tolerance_mm=TOL,
                      original_regions_match_backup=True,
                      samples=[r for r in rows if r['surface'] in
                               ('Surf-drop-top-00-09','Surf-drop-left-01-01','Surf-drop-right-20-82')])
    finally:
        db.close()
    mapping = out/'exposure_mapping.csv'
    with mapping.open('w',newline='',encoding='ascii') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    result['mapping_sha256'] = hashlib.sha256(mapping.read_bytes()).hexdigest()
    result['closed_cae_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    (out/'surface_audit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',
                                          encoding='ascii',newline='\n')


if __name__ == '__main__':
    main()
