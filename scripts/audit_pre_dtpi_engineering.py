"""Supplement the v4 readback with native region, section and substrate audits."""
import math
from collections import Counter
from check_pre_dtpi_exposed_surfaces import original_regions
from check_pre_dtpi_top_surfaces import read_side


def inspect_base(p, expected, owners, base, coords):
    """Classify by actual incidence, independently of stored aggregate face numbers."""
    families = [('bottom','S_BASE_BOTTOM',0,86),('left','S_BASE_LEFT',1,4),
                ('right','S_BASE_RIGHT',1,4),('top-left','S_BASE_TOP_LEFT',0,2),
                ('top-right','S_BASE_TOP_RIGHT',0,2)]
    singles = set()
    rows = []
    for family,aggregate,axis,count in families:
        edges = sorted(expected[aggregate],key=lambda item: min(coords[n][axis] for n in item[1]))
        assert len(edges) == count
        for index,(label,edge) in enumerate(edges,1):
            name = 'Surf-base-%s-%02d' % (family,index)
            owner,side,nodes = read_side(p.surfaces[name])
            assert owner == label and owner in base and owners[edge] == [owner]
            assert tuple(sorted(nodes)) == edge and edge not in singles
            expected[name] = {(label,edge)}
            singles.add(edge)
            a,b = (coords[n] for n in nodes)
            rows.append((name,family,index,aggregate,label,'S%d'%side,nodes[0],*a,nodes[1],*b,
                         math.dist(a,b),len(owners[edge])))
    exterior = {edge for edge,labs in owners.items() if len(labs)==1 and labs[0] in base}
    perimeter = {edge for edge,labs in owners.items() if len(base.intersection(labs))==1}
    interface = set()
    for j in range(1,83):
        label,_,pair = read_side(p.surfaces['Surf-drop-top-00-%02d'%j])
        edge = tuple(sorted(pair))
        assert label in base.intersection(owners[edge]) and len(owners[edge])==2
        interface.add(edge)
    assert singles == exterior and singles.isdisjoint(interface)
    assert perimeter == singles | interface and len(perimeter)==180
    def length(edges):
        return sum(math.dist(coords[a],coords[b]) for a,b in edges)
    assert (length(exterior),length(interface),length(perimeter)) == (315.,205.,520.)
    return rows, dict(exposed_edges=98,exposed_length_mm=315.,shared_footprint_edges=82,
                      shared_length_mm=205.,substrate_perimeter_edges=180,substrate_perimeter_mm=520.,
                      new_side_counts=dict(Counter(row[5] for row in rows)))


def inspect_engineering(m,p,inst,tables,additional,original_count):
    assert p.name=='Plate_and_wall' and inst.name=='Workpiece'
    assert tuple(m.rootAssembly.instances.keys())==('Workpiece',)
    assert all(tuple(a.coordinates)==tuple(b.coordinates) and a.label==b.label
               for a,b in zip(p.nodes,inst.nodes)) and len(p.nodes)==len(inst.nodes)
    all_sets = {k for k in p.sets.keys() if k.startswith('Set-drop-')}
    assert all_sets == {'Set-drop-%02d-%02d'%(i,j) for i in range(1,21) for j in range(1,83)}
    for key in all_sets:
        i,j = key.split('-')[-2:]
        labels = [e.label for e in p.sets[key].elements]
        assert len(labels)==1 and labels==[e.label for e in p.sets['ACT_L%s_B%s'%(i,j)].elements]
    regions=original_regions(p,set(),original_count+len(additional))
    assert regions == original_regions(inst,set(),original_count+len(additional))
    old_regions = original_regions(p,additional,original_count) if additional else regions
    assert set(tables)=={'density','conductivity','specificHeat','elastic','expansion'}
    materials = {}
    for name,mat in m.materials.items():
        props={}
        for key,source in tables.items():
            prop=getattr(mat,key)
            # The v4 checker also tests temperatureDependency and every scalar.
            assert tuple(tuple(row) for row in source)==tuple(prop.table)
            temps=[row[-1] for row in prop.table]
            assert all(b>a for a,b in zip(temps,temps[1:]))
            props[key]=dict(rows=len(temps),columns=len(source[0]),temperature_dependent=True,
                            interval_degC=[temps[0],temps[-1]],exact_table_match=True)
        missing={k:getattr(mat,k,None) is None for k in ('plastic','latentHeat','userMaterial',
                                                          'heatGeneration','depvar')}
        assert all(missing.values()),missing
        materials[name]=dict(properties=props,absent_behaviors=missing,expansion_reference_degC=mat.expansion.zero)
    section_classes={name:type(sec).__name__ for name,sec in m.sections.items()}
    assert set(section_classes.values())=={'HomogeneousSolidSection'},section_classes
    assert sorted(section_classes)==['SEC_BASE','SEC_WALL']
    assert not m.rootAssembly.sets.keys() and not m.rootAssembly.surfaces.keys()
    return dict(part=p.name,instance=inst.name,dependent=True,instance_count=1,
                part_and_instance_coordinates_identical=True,part_and_instance_regions=regions,
                inherited_regions_match=True,original_regions=old_regions,materials=materials,
                section_classes=section_classes,root_assembly_sets=0,root_assembly_surfaces=0)
