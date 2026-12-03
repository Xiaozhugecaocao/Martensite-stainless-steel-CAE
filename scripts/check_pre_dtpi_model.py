"""Independent Abaqus/CAE readback. Run from the database directory.
WAAM_EVIDENCE is the evidence directory. WAAM_MATERIAL selects the same local
reference tables as the builder, or EMPTY for an explicitly materials-free build.
Checks the saved objects against the v4 specification without importing the builder.
"""
import csv
import hashlib
import json
import math
from builtins import sum
import os
import sys
from collections import defaultdict
from pathlib import Path
from abaqus import openMdb
import assembly, interaction, load, material, mesh, part, section, step
from abaqusConstants import SET, UNSET, CREATED, FROM_SECTION, ON

path = Path(os.environ.get('WAAM_DATABASE', 'WAAM_2D_PRE_DTPI_V4.cae')).resolve()
out = Path(os.environ['WAAM_EVIDENCE'])
out.mkdir(parents=True, exist_ok=True)
ref = os.environ['WAAM_MATERIAL']
tables = {} if ref == 'EMPTY' else json.loads(Path(ref).read_text())
db = openMdb(str(path))
names = ['WAAM_2D_HEAT_PRE_DTPI','WAAM_2D_MECH_BC01_PRE_DTPI','WAAM_2D_MECH_BC02_PRE_DTPI']
archive_name = os.environ.get('WAAM_ARCHIVE_MODEL')
selected = [archive_name] if archive_name else names
assert set(selected) <= set(names) and sorted(db.models.keys()) == selected and not db.jobs.keys()
audit = dict(database_filename=path.name, database_version=db.version,
             models={}, jobs=list(db.jobs.keys()), coordinate_tolerance_mm=0.000003)
wall_x = [23.5+2.5*j for j in range(83)]
base_x = [0,10]+wall_x+[242,252]
base_y = [0,2,4,6,8]
wall_y = [round(8+2.4*i,5) for i in range(21)]
ideal = {(x,y) for x in base_x for y in base_y} | {(x,y) for x in wall_x for y in wall_y}
cells = {(x,x2,y,y2) for xs,ys in [(base_x,base_y),(wall_x,wall_y)]
         for x,x2 in zip(xs,xs[1:]) for y,y2 in zip(ys,ys[1:])}
surface_owners = {}
for tag in ('BASE_BOTTOM','BASE_LEFT','BASE_RIGHT','BASE_TOP_LEFT','BASE_TOP_RIGHT',
            'WALL_LEFT','WALL_RIGHT','WALL_TOP','INTERFACE_BASE','INTERFACE_WALL'):
    surface_owners['S_'+tag] = set()
for i in range(1,21):
    surface_owners['S_LAYER_%02d_TOP'%i] = set()

def digest(structure):
    return hashlib.sha256(json.dumps(structure, separators=(',',':')).encode()).hexdigest()

def signed_area(pts):
    return sum(x*v-u*y for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]))/2.

def surface_edges(s):
    res = set()
    assert len(s.elements) == len(s.sides)
    for e, side in zip(s.elements,s.sides):
        i = int(str(side)[-1])-1
        nodes=e.getNodes()
        res.add((e.label,tuple(sorted((nodes[i].label,nodes[(i+1)%4].label)))))
    return res

def write_csv(name, header, rows):
    with (out/name).open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)

fingerprints = []
for name in selected:
    index = names.index(name)
    m = db.models[name]
    assert len(m.parts) == len(m.rootAssembly.instances) == 1
    p = list(m.parts.values())[0]
    inst = list(m.rootAssembly.instances.values())[0]
    assert inst.dependent == ON and inst.partName == p.name
    assert len(p.faces)==1726 and len(p.features)>=2
    empty = {k:len(getattr(m,k)) for k in ('loads','interactions','constraints','predefinedFields','analyticalFields')}
    assert not any(empty.values()) and list(m.steps.keys())==['Initial']
    coords={n.label:tuple(n.coordinates[:2]) for n in p.nodes}
    xy={k:tuple(round(v,5) for v in pt) for k,pt in coords.items()}
    assert len(coords)==2095 and set(xy.values())==ideal
    residual=max(math.dist(coords[k],xy[k]) for k in xy)
    assert residual<=audit['coordinate_tolerance_mm']
    assert {n.label:tuple(n.coordinates[:2]) for n in inst.nodes}==coords
    conn={e.label:tuple(n.label for n in e.getNodes()) for e in p.elements}
    assert {e.label:tuple(n.label for n in e.getNodes()) for e in inst.elements}==conn
    types=sorted({str(e.type) for e in p.elements})
    assert types==[['DC2D4'],['CPS4'],['CPS4']][index]
    owners=defaultdict(list)
    boxes={}
    areas={}
    jac=[]
    regions={'BASE':[], 'WALL':[]}
    aspects=defaultdict(list)
    for label,nodes in conn.items():
        assert len(set(nodes))==4
        pts=[xy[n] for n in nodes]
        xs,ys=zip(*pts)
        lo,hi,b,t=min(xs),max(xs),min(ys),max(ys)
        box=(lo,hi,b,t)
        assert set(pts)=={(lo,b),(hi,b),(hi,t),(lo,t)} and box not in boxes
        boxes[box]=label
        region='BASE' if t<=8 else 'WALL'
        regions[region].append(label)
        real_pts=[coords[n] for n in nodes]
        areas[label]=signed_area(real_pts)
        assert areas[label]>0
        aspects[region].append((hi-lo)/(t-b))
        for j,n in enumerate(nodes):
            nx=nodes[(j+1)%4]
            owners[tuple(sorted((n,nx)))].append(label)
            a1,a2=real_pts[j]
            u,v=real_pts[(j+1)%4]
            q,r=real_pts[(j-1)%4]
            jac.append(((u-a1)*(r-a2)-(v-a2)*(q-a1))/4.)
    assert set(boxes)==cells and len(conn)==1984 and min(jac)>0
    assert set(n for ns in conn.values() for n in ns)==set(coords)
    assert all(len(o) in (1,2) for o in owners.values())
    adj=defaultdict(set)
    for o in owners.values():
        if len(o)==2:
            a,b=o
            adj[a].add(b)
            adj[b].add(a)
    seen=set()
    queue=[next(iter(conn))]
    while queue:
        k=queue.pop()
        if k not in seen:
            seen.add(k)
            queue.extend(adj[k]-seen)
    assert seen==set(conn)
    outer={edge for edge,el in owners.items() if len(el)==1}
    perimeter=sum(math.dist(coords[a],coords[b]) for a,b in outer)
    assert len(outer)==220 and abs(perimeter-616)<1e-5

    base,wall=(set(regions[k]) for k in ('BASE','WALL'))
    nodes_base={n for e in base for n in conn[e]}
    nodes_wall={n for e in wall for n in conn[e]}
    shared=nodes_base & nodes_wall
    assert (len(base),len(wall),len(nodes_base),len(nodes_wall),len(shared))==(344,1640,435,1743,83)
    assert {xy[n] for n in shared}=={(x,8) for x in wall_x}
    interface = [(a,b) for (a,b), labs in owners.items() if base.intersection(labs) and wall.intersection(labs)]
    interface_length = sum(math.dist(coords[a],coords[b]) for a,b in interface)
    assert len(interface)==82 and abs(interface_length-205.0)<1e-5
    def elements(key):
        return {e.label for e in p.sets[key].elements}
    assert elements('E_ALL')==set(conn) and elements('E_BASE')==base and elements('E_DEPOSIT_ALL')==wall
    node_sets={'N_ALL':set(coords),'N_BASE':nodes_base,'N_DEPOSIT_ALL':nodes_wall,
               'N_DEPOSIT_ONLY':nodes_wall-nodes_base,'N_BASE_WALL_INTERFACE':shared}
    for suffix,targets in [('LEFT_BOTTOM',[0]),('RIGHT_BOTTOM',[252]),('SUPPORT_LEFT',[0,10]),
                           ('SUPPORT_RIGHT',[242,252]),('BOTTOM_MIDDLE',wall_x)]:
        node_sets['N_'+suffix]={n for n,(x,y) in xy.items() if y==0 and x in targets}
    for key, expected in node_sets.items():
        assert {n.label for n in p.sets[key].nodes}==expected,key
    manifest=[]
    blocks={}
    layer_sizes=[]
    for i in range(1,21):
        row=[]
        for j in range(1,83):
            key='ACT_L%02d_B%02d'%(i,j)
            box=wall_x[j-1],wall_x[j],wall_y[i-1],wall_y[i]
            label=boxes[box]
            assert elements(key)=={label}
            row.append(label)
            blocks[label]=key
            area=areas[label]
            manifest.append([key,i,j,*box,label,1,round(area,6),round(7*area,6),
                             '+X' if i%2 else '-X',j if i%2 else 83-j])
        assert elements('E_LAYER_%02d'%i)==set(row)
        layer_sizes.append(len(row))
    assert len(blocks)==1640 and set(blocks)==wall
    assert len([k for k in p.sets.keys() if k.startswith('ACT_')])==1640
    sums={r:sum(areas[k] for k in labs) for r,labs in regions.items()}
    assert abs(sums['BASE']-2016)<1e-6 and abs(sums['WALL']-9840)<1e-6

    # Classify each actual edge independently of its winding and stored face number.
    expected={k:set() for k in surface_owners}
    for edge,labs in owners.items():
        (x,y),(u,v)=[xy[n] for n in edge]
        for label in labs:
            names_here=[]
            if len(labs)==1:
                if y==v:
                    tag='BASE_BOTTOM' if y==0 else 'WALL_TOP' if y==56 else 'BASE_TOP_LEFT' if max(x,u)<=23.5 else 'BASE_TOP_RIGHT'
                else:
                    tag={0:'BASE_LEFT',252:'BASE_RIGHT',23.5:'WALL_LEFT',228.5:'WALL_RIGHT'}[x]
                names_here.append('S_'+tag)
            if y==v==8 and len(labs)==2:
                names_here.append('S_INTERFACE_BASE' if label in base else 'S_INTERFACE_WALL')
            if y==v and y in wall_y[1:] and label in wall:
                if min(xy[n][1] for n in conn[label])<y:
                    names_here.append('S_LAYER_%02d_TOP'%wall_y.index(y))
            for key in names_here:
                expected[key].add((label,edge))
    if archive_name == names[0] and os.environ.get('WAAM_CHECK_DROP_TOP') == '1':
        for i in range(1,21):
            for label,edge in expected['S_LAYER_%02d_TOP' % i]:
                suffix = blocks[label].removeprefix('ACT_L').replace('_B', '-')
                expected['Surf-drop-top-' + suffix] = {(label, edge)}
    if archive_name == names[0] and os.environ.get('WAAM_CHECK_EXPOSED') == '1':
        for label,edge in expected['S_INTERFACE_BASE']:
            x = min(xy[n][0] for n in edge)
            col = wall_x.index(x) + 1
            expected['Surf-drop-top-00-%02d' % col] = {(label,edge)}
        for end in ('LEFT','RIGHT'):
            for label,edge in expected['S_WALL_'+end]:
                suffix = blocks[label].removeprefix('ACT_L').replace('_B', '-')
                expected['Surf-drop-%s-%s' % (end.lower(),suffix)] = {(label,edge)}
    engineering = os.environ.get('WAAM_ENGINEERING') == '1'
    new_names = set()
    if engineering:
        sys.path.insert(0, os.environ['WAAM_SCRIPTS'])
        from audit_pre_dtpi_engineering import inspect_base, inspect_engineering
        if index == 0 and os.environ.get('WAAM_CHECK_BASE') == '1':
            rows,boundary = inspect_base(p,expected,owners,base,coords)
            new_names = {row[0] for row in rows}
            write_csv('substrate_surface_mapping.csv',
                      ['surface','family','spatial_index','aggregate','element_label','local_side',
                       'node_1','x1_mm','y1_mm','node_2','x2_mm','y2_mm','length_mm','mesh_owners'],rows)
    assert set(p.surfaces.keys())==set(expected), (set(expected)-set(p.surfaces.keys()),set(p.surfaces.keys())-set(expected))
    for key,edges in expected.items():
        assert edges and surface_edges(p.surfaces[key])==edges,key
    sections={}
    assert len(p.sectionAssignments)==len(m.sections)==len(m.materials)==2
    for assignment in p.sectionAssignments:
        assert not assignment.suppressed and assignment.thicknessAssignment==FROM_SECTION
        region=p.sets[assignment.region[0]]
        members={e.label for f in region.faces for e in f.getElements()}
        role='BASE' if members==base else 'WALL'
        assert members==set(regions[role]) and role not in sections
        assert len(region.faces)=={'BASE':86,'WALL':1640}[role]
        section=m.sections[assignment.sectionName]
        assert section.thickness=={'BASE':76,'WALL':7}[role] and section.material=='MAT_'+role+'_20Cr13'
        mat=m.materials[section.material]
        for key,values in tables.items():
            prop=getattr(mat,key)
            assert prop.temperatureDependency==ON
            assert [list(row) for row in prop.table]==values,(role,key)
        if tables:
            assert mat.expansion.zero==25.
        sections[role]=dict(name=section.name,material=mat.name,faces=len(region.faces),
                            elements=len(members),thickness_mm=section.thickness,
                            volume_mm3=round(sums[role]*section.thickness,6),
                            table_rows={k:len(getattr(mat,k).table) for k in tables})
    assert set(sections)==set(regions)

    active=[]
    bc_detail={}
    step=m.steps['Initial']
    for key,bc in m.boundaryConditions.items():
        state=step.boundaryConditionStates[key]
        assert not bc.suppressed and state.status==CREATED and bc.localCsys is None
        assert bc.region[2]==inst.name
        ns=inst.sets[bc.region[0]].nodes
        directions=[]
        for dof in ('u1','u2','u3','ur1','ur2','ur3'):
            flag=getattr(state,dof+'State')
            if flag!=UNSET:
                assert flag==SET and getattr(state,dof)==0.0
                directions.append(dof)
                active.extend((xy[n.label],dof) for n in ns)
        bc_detail[key]=dict(region=bc.region[0],node_labels=[n.label for n in ns],directions=directions,
                            xy_mm=[xy[n.label] for n in ns])
    restraints=[[],[((0,0),'u1'),((0,0),'u2'),((252,0),'u2')],
                [((0,0),'u1')]+[((x,0),'u2') for x in (0,10,242,252)]][index]
    assert sorted(active)==sorted(restraints) and len(bc_detail)==[0,2,3][index]
    topology=digest([sorted(coords.items()),sorted(conn.items()),sorted(blocks.items())])
    fingerprints.append(topology)
    audit['models'][name]=dict(element_types=types, elements=len(conn), nodes=len(coords), native_faces=len(p.faces),
        layers=len(layer_sizes),elements_per_layer=layer_sizes,activation_sets=len(blocks),
        wall_elements=len(wall),base_elements=len(base),part_sets=len(p.sets),wall_nodes=len(nodes_wall),base_nodes=len(nodes_base),
        interface_edges=len(interface),interface_length_mm=interface_length,
        shared_nodes=len(shared), max_coordinate_error_mm=residual, boundary_edges=len(outer),perimeter_mm=perimeter,
        connected_components=1, minimum_corner_jacobian_mm2=min(jac), area_mm2=sums,
        max_aspect={k:max(v) for k,v in aspects.items()}, surfaces={k:len(v) for k,v in expected.items()},
        sections=sections,scalar_displacement_constraints=len(active),boundary_conditions=bc_detail,
        topology_sha256=topology, steps=list(m.steps.keys()),empty_repositories=empty)
    if index==0:
        write_csv('block_manifest.csv',['element_set','layer','spatial_index','x_min_mm','x_max_mm','y_min_mm','y_max_mm',
                  'element_label','element_count','area_mm2','candidate_volume_mm3','planned_direction','sequence_in_layer'],manifest)
        edges=[]
        for (n1,n2),labs in sorted(owners.items()):
            row=[n1,n2]
            for el in sorted(labs):
                j=next(j for j in range(4) if set((conn[el][j],conn[el][(j+1)%4]))=={n1,n2})
                row.extend([el, 'S%d'%(j+1),blocks.get(el,'BASE')])
            edges.append(row+['']*(8-len(row)))
        write_csv('edge_adjacency.csv',['node_1','node_2','owner_a','side_a','region_a','owner_b','side_b','region_b'],edges)
    if engineering:
        report = inspect_engineering(m,p,inst,tables,new_names,1792 if index==0 else 30)
        if new_names:
            report['substrate_boundary']=boundary
        audit['models'][name]['engineering'] = report
assert len(set(fingerprints))==1
db.close()
audit['database_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
audit['readback']='Reopened the saved CAE in a separate kernel; hash taken after closing.'
(out/'model_audit.json').write_text(json.dumps(audit,sort_keys=True,indent=2)+'\n',encoding='ascii',newline='\n')
