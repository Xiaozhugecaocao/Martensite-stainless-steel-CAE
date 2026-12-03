"""Run with Abaqus/CAE 2024 noGUI from an empty local build directory.
Set WAAM_ROOT to the repository root and WAAM_MATERIAL to the reviewed local
material JSON. For an explicitly geometry-only reconstruction use WAAM_MATERIAL=EMPTY.
Writes the CAE in the working directory; refuses to overwrite it.
"""
import os
import sys
import json
from pathlib import Path
from abaqus import mdb, session
from abaqusConstants import *
import mesh

root = Path(os.environ['WAAM_ROOT'])
sys.path.insert(0, str(root / 'models/sanity/pre_dtpi'))
import build_config as c

target = Path.cwd() / c.DATABASE
if target.exists():
    raise FileExistsError(str(target))
materials_file = os.environ['WAAM_MATERIAL']
tables = {} if materials_file == 'EMPTY' else json.loads(Path(materials_file).read_text())
if materials_file != 'EMPTY' and set(tables) != {'density', 'conductivity', 'specificHeat', 'elastic', 'expansion'}:
    raise ValueError('Incomplete material input')

margin = (c.BASE_LENGTH - c.WALL_LENGTH) / 2.0
dx = c.WALL_LENGTH / c.COLUMNS
xs = [margin + j * dx for j in range(c.COLUMNS + 1)]
ys = [c.BASE_HEIGHT + i * c.LAYER_HEIGHT for i in range(c.LAYERS + 1)]
assert 0 < c.SUPPORT_LENGTH < margin and c.LAYERS * c.COLUMNS == 1640
base_x = [0.0, c.SUPPORT_LENGTH] + xs + [c.BASE_LENGTH-c.SUPPORT_LENGTH, c.BASE_LENGTH]

def lines(sk, poly):
    for a, b in zip(poly, poly[1:]):
        sk.Line(point1=a, point2=b)

mdb.models.changeKey(fromName='Model-1', toName=c.BC02)
m = mdb.models[c.BC02]
p = m.Part(name=c.PART, dimensionality=TWO_D_PLANAR, type=DEFORMABLE_BODY)
outline = m.ConstrainedSketch(name='Longitudinal outline', sheetSize=600)
lines(outline, [(0,0), (c.BASE_LENGTH,0), (c.BASE_LENGTH,ys[0]), (xs[-1],ys[0]),
                (xs[-1],ys[-1]), (xs[0],ys[-1]), (xs[0],ys[0]), (0,ys[0]), (0,0)])
p.BaseShell(sketch=outline)
grid = m.ConstrainedSketch(name='Partition grid', sheetSize=600)
for x in base_x[1:-1]:
    height = ys[-1] if xs[0] < x < xs[-1] else ys[0]
    grid.Line(point1=(x,0), point2=(x,height))
for y in ys[:-1]:
    grid.Line(point1=(xs[0], y), point2=(xs[-1], y))
p.PartitionFaceBySketch(faces=p.faces[:], sketch=grid)
assert len(p.faces) == 1726

base_faces = p.faces.getByBoundingBox(yMax=c.BASE_HEIGHT+1e-5)
wall_faces = p.faces.getByBoundingBox(yMin=c.BASE_HEIGHT-1e-5)
for role, faces, width in [('BASE', base_faces, c.BASE_WIDTH), ('WALL', wall_faces, c.WALL_WIDTH)]:
    mat = m.Material(name='MAT_'+role+'_20Cr13')
    for prop, values in tables.items():
        kw = dict(temperatureDependency=ON, table=tuple(tuple(r) for r in values))
        if prop == 'expansion':
            kw['zero'] = 25.0  # Source secant datum; no temperature field is created.
        getattr(mat, prop[0].upper()+prop[1:])(**kw)
    sec = m.HomogeneousSolidSection(name='SEC_'+role, material=mat.name, thickness=width)
    reg = p.Set(name='G_'+role, faces=faces)
    p.SectionAssignment(region=reg, sectionName=sec.name)

p.setMeshControls(regions=p.faces[:], elemShape=QUAD, technique=STRUCTURED)
p.setElementType(regions=(p.faces[:],), elemTypes=(mesh.ElemType(elemCode=CPS4, elemLibrary=STANDARD),))
base_vertical = []
single_span = []
for edge in p.edges:
    ends = [p.vertices[i].pointOn[0] for i in edge.getVertices()]
    is_base_vertical = abs(ends[0][1]-ends[1][1]) > c.BASE_HEIGHT-1e-6
    (base_vertical if is_base_vertical else single_span).append(edge)
for edges, count in [(base_vertical, c.BASE_ROWS), (single_span, 1)]:
    p.seedEdgeByNumber(edges=tuple(edges), number=count, constraint=FIXED)
p.generateMesh()
assert (len(p.nodes), len(p.elements)) == (2095, 1984)

def eset(name, labels):
    p.SetFromElementLabels(name=name, elementLabels=tuple(sorted(labels)))

def nset(name, labels):
    p.SetFromNodeLabels(name=name, nodeLabels=tuple(sorted(labels)))

def face_elements(faces):
    return {e.label for f in faces for e in f.getElements()}

base = face_elements(base_faces)
wall = face_elements(wall_faces)
eset('E_BASE', base)
eset('E_DEPOSIT_ALL', wall)
eset('E_ALL', base | wall)
for i in range(c.LAYERS):
    layer = []
    for j in range(c.COLUMNS):
        xy = ((xs[j]+xs[j+1])/2.0, (ys[i]+ys[i+1])/2.0, 0.)
        face = p.faces.findAt(xy)
        labels = [e.label for e in face.getElements()]
        assert len(labels) == 1
        eset('ACT_L%02d_B%02d' % (i+1,j+1), labels)
        layer.extend(labels)
    eset('E_LAYER_%02d' % (i+1), layer)

base_nodes = {n.label for e in p.sets['E_BASE'].elements for n in e.getNodes()}
wall_nodes = {n.label for e in p.sets['E_DEPOSIT_ALL'].elements for n in e.getNodes()}
for name, labels in [('N_BASE',base_nodes), ('N_DEPOSIT_ALL',wall_nodes),
                     ('N_ALL',base_nodes | wall_nodes), ('N_DEPOSIT_ONLY',wall_nodes-base_nodes),
                     ('N_BASE_WALL_INTERFACE',base_nodes & wall_nodes)]:
    nset(name, labels)
bottom = [(n.label,n.coordinates[0]) for n in p.nodes if abs(n.coordinates[1]) < 1e-6]
for name, lo, hi in [('LEFT_BOTTOM',0,0), ('RIGHT_BOTTOM',c.BASE_LENGTH,c.BASE_LENGTH),
                     ('SUPPORT_LEFT',0,c.SUPPORT_LENGTH), ('SUPPORT_RIGHT',base_x[-2],base_x[-1]),
                     ('BOTTOM_MIDDLE',c.SUPPORT_LENGTH+1e-5,base_x[-2]-1e-5)]:
    nset('N_'+name, [label for label,x in bottom if lo <= x <= hi])

# Element-side surfaces preserve the owner on shared edges. Edge i runs from
# the i-th corner in the actual counterclockwise connectivity to the next.
from collections import defaultdict
surface_sides = defaultdict(lambda: defaultdict(list))
for e in p.elements:
    nodes = e.getNodes()
    for j, node in enumerate(nodes):
        x,y = node.coordinates[:2]
        x2,y2 = nodes[(j+1)%4].coordinates[:2]
        names = []
        if abs(y-y2) < 1e-5:
            if abs(y) < 1e-5:
                names.append('BASE_BOTTOM')
            elif abs(y-ys[0]) < 1e-5:
                mid = (x+x2)/2.
                if mid < xs[0] or mid > xs[-1]:
                    names.append('BASE_TOP_LEFT' if mid < xs[0] else 'BASE_TOP_RIGHT')
                else:
                    names.append('INTERFACE_BASE' if e.label in base else 'INTERFACE_WALL')
            elif e.label in wall and x2 < x:  # top edge of its wall owner
                k = int(round((y-ys[0])/c.LAYER_HEIGHT))
                names.append('LAYER_%02d_TOP' % k)
                if k == c.LAYERS:
                    names.append('WALL_TOP')
        elif abs(x-x2) < 1e-5:
            for pos, name in [(0,'BASE_LEFT'), (c.BASE_LENGTH,'BASE_RIGHT'),
                              (xs[0],'WALL_LEFT'), (xs[-1],'WALL_RIGHT')]:
                if abs(x-pos)<1e-5 and ('WALL' not in name or e.label in wall):
                    names.append(name)
        for name in names:
            surface_sides['S_'+name][j+1].append(e.label)
for name, groups in surface_sides.items():
    args = {'face%dElements' % side: p.elements.sequenceFromLabels(labels=tuple(labels))
            for side, labels in groups.items()}
    p.Surface(name=name, **args)

m.rootAssembly.Instance(name=c.INSTANCE, part=p, dependent=ON)
heat = mdb.Model(name=c.HEAT, objectToCopy=m)
model1 = mdb.Model(name=c.BC01, objectToCopy=m)
hp = heat.parts[c.PART]
hp.setElementType(regions=(hp.faces[:],), elemTypes=(mesh.ElemType(elemCode=DC2D4, elemLibrary=STANDARD),))
heat.rootAssembly.regenerate()

def support(model, name, set_name, **kw):
    region = model.rootAssembly.instances[c.INSTANCE].sets[set_name]
    model.DisplacementBC(name=name, createStepName='Initial', region=region, **kw)
support(model1,'Left_pin','N_LEFT_BOTTOM',u1=SET,u2=SET)
support(model1,'Right_roller','N_RIGHT_BOTTOM',u2=SET)
support(m,'Left_strip_vertical','N_SUPPORT_LEFT',u2=SET)
support(m,'Right_strip_vertical','N_SUPPORT_RIGHT',u2=SET)
support(m,'Left_horizontal_datum','N_LEFT_BOTTOM',u1=SET)
for model in (m,model1,heat):
    assert list(model.steps.keys()) == ['Initial']
session.viewports[session.currentViewportName].setValues(displayedObject=m.rootAssembly)
mdb.saveAs(pathName=str(target))
mdb.close()
