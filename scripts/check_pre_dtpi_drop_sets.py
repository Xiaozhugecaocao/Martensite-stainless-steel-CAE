"""Reopen WAAM_DATABASE in a fresh Abaqus kernel and write the mapping to WAAM_EVIDENCE.

Check each saved name from its independently specified target rectangle. Compare
the complete mapping, including actual labels and centres, across all models.
"""
import csv
import hashlib
import json
import os
from builtins import sum
from pathlib import Path
from abaqus import openMdb
import assembly, mesh, part

MODELS = ('WAAM_2D_HEAT_PRE_DTPI', 'WAAM_2D_MECH_BC01_PRE_DTPI', 'WAAM_2D_MECH_BC02_PRE_DTPI')
TOL = 0.000003


def labels(region):
    return {e.label for e in region.elements}


def read_model(model):
    p = model.parts['Plate_and_wall']
    inst = model.rootAssembly.instances['Workpiece']
    wall = labels(p.sets['E_DEPOSIT_ALL'])
    base = labels(p.sets['E_BASE'])
    names = {'Set-drop-%02d-%02d' % (i, j) for i in range(1, 21) for j in range(1, 83)}
    assert {k for k in p.sets.keys() if k.lower().startswith('set-drop-')} == names
    assert {k for k in inst.sets.keys() if k.lower().startswith('set-drop-')} == names
    assert len(wall) == 1640 and len(base) == 344 and not wall.intersection(base)
    assert len(p.elements) == 1984 and len(p.nodes) == 2095
    assert list(model.steps.keys()) == ['Initial']
    seen = set()
    rows = []
    max_error = 0.0
    for i in range(1, 21):
        layer = labels(p.sets['E_LAYER_%02d' % i])
        covered_layer = set()
        for j in range(1, 83):
            name = 'Set-drop-%02d-%02d' % (i, j)
            region = p.sets[name]
            assert len(region.elements) == 1, name
            assert not any(len(getattr(region, k)) for k in ('cells','faces','edges','vertices')), name
            element = region.elements[0]
            assert {n.label for n in region.nodes} == {n.label for n in element.getNodes()}, name
            label = element.label
            assert len(inst.sets[name].elements) == 1 and labels(inst.sets[name]) == {label}, name
            assert labels(p.sets['ACT_L%02d_B%02d' % (i, j)]) == {label}, name
            assert label not in seen and label in wall and label not in base and label in layer, name
            seen.add(label)
            covered_layer.add(label)
            points = [tuple(n.coordinates[:2]) for n in element.getNodes()]
            assert len(points) == 4, name
            x1, x2 = 23.5 + 2.5*(j-1), 23.5 + 2.5*j
            y1, y2 = 8 + 2.4*(i-1), 8 + 2.4*i
            for x, y in ((x1,y1), (x2,y1), (x1,y2), (x2,y2)):
                error = min(max(abs(u-x), abs(v-y)) for u, v in points)
                assert error <= TOL, (name, error)
                max_error = max(max_error, error)
            cx, cy = [sum(pt[k] for pt in points)/4.0 for k in range(2)]
            assert abs(cx-(x1+x2)/2) <= TOL and abs(cy-(y1+y2)/2) <= TOL
            rows.append((name, i, j, label, cx, cy))
        assert covered_layer == layer
    assert seen == wall and seen.isdisjoint(base)
    metrics = dict(part=p.name, instance=inst.name, named_part_element_sets=len(names),
                   all_part_sets=len(p.sets), instance_singletons_checked=len(rows),
                   legacy_singletons_matched=len(rows), unique_covered_wall_elements=len(seen),
                   uncovered_wall_elements=len(wall-seen), base_elements_in_sets=len(base & seen),
                   duplicate_assignments=len(rows)-len(seen), layers=20, elements_per_layer=82,
                   max_corner_coordinate_error_mm=max_error, steps=list(model.steps.keys()))
    return rows, metrics


path = Path(os.environ['WAAM_DATABASE']).resolve()
out = Path(os.environ['WAAM_EVIDENCE'])
out.mkdir(parents=True, exist_ok=True)
db = openMdb(str(path))
audit = dict(database=path.name, models={}, coordinate_tolerance_mm=TOL)
try:
    archive_name = os.environ.get('WAAM_ARCHIVE_MODEL')
    selected = (archive_name,) if archive_name else MODELS
    assert set(selected) <= set(MODELS) and set(db.models.keys()) == set(selected) and not db.jobs.keys()
    audit['jobs'] = list(db.jobs.keys())
    reference = None
    for name in selected:
        rows, audit['models'][name] = read_model(db.models[name])
        if reference is None:
            reference = rows
        assert rows == reference, name
finally:
    db.close()
manifest = out/'set_mapping.csv'
with manifest.open('w', newline='', encoding='ascii') as stream:
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(('set_name','layer','spatial_index','element_label','center_x_mm','center_y_mm'))
    writer.writerows(reference)
audit.update(mapping_identical_across_models=True if len(selected) > 1 else None, mapping_rows=len(reference),
             database_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
             mapping_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest())
(out/'set_audit.json').write_text(json.dumps(audit, indent=2, sort_keys=True)+'\n', encoding='ascii', newline='\n')
