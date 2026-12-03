"""Open the local CAE in the GUI with the BC-02 Initial assembly on display.
Start from the CAE directory: abaqus cae script=<absolute path to this script>.
If WAAM_FIGURES names an existing directory, also export the native review viewports.
For the single heat archive open its review copy in CAE first, then run this
script with WAAM_FIGURES set. Use the Load module at Initial for single-model
mechanical GUI captures.
"""
import os
from pathlib import Path
from abaqus import session, mdb, openMdb
from abaqusConstants import *
import displayGroupMdbToolset as dgm
from driverUtils import executeOnCaeStartup
executeOnCaeStartup()
path = Path.cwd() / 'WAAM_2D_PRE_DTPI_V4.cae'
current = Path(mdb.pathName).resolve() if mdb.pathName else None
heat_archive = current is not None and current.name == 'WAAM_2D_HEAT_PRE_DTPI.cae'
if heat_archive:
    path = current
db = mdb if mdb.pathName and Path(mdb.pathName).resolve()==path.resolve() else openMdb(str(path))
vp = session.viewports[session.currentViewportName]
vp.maximize()
vp.viewportAnnotationOptions.setValues(triad=OFF, title=OFF, state=OFF, compass=OFF)
session.graphicsOptions.setValues(backgroundStyle=SOLID, backgroundColor='#FAFAF7')
session.printOptions.setValues(rendition=COLOR, vpDecorations=OFF, vpBackground=ON)
session.pngOptions.setValues(imageSize=(1920,740))
folder=os.environ.get('WAAM_FIGURES')

def show(model, mesh_on, bcs_on):
    vp.setValues(displayedObject=model.rootAssembly)
    vp.assemblyDisplay.setValues(mesh=mesh_on, bcs=bcs_on, loads=OFF, interactions=OFF, step='Initial')
    vp.view.setValues(session.views['Front'])
    vp.view.fitView()
    vp.view.zoom(zoomFactor=0.91)
    vp.forceRefresh()

def export(name):
    session.printToFile(fileName=str(Path(folder)/name),format=PNG,canvasObjects=(vp,))

if heat_archive:
    from abaqus import highlight
    model=db.models[path.stem]
    show(model,ON,OFF)
    if folder:
        export('Heat-mesh')
    instance=model.rootAssembly.instances['Workpiece']
    for key in sorted(instance.surfaces.keys()):
        if key.startswith('Surf-base-'):
            highlight(instance.surfaces[key])
    if folder:
        vp.forceRefresh()
        export('Heat-substrate-exterior')
else:
    bc02=db.models['WAAM_2D_MECH_BC02_PRE_DTPI']
    bc01=db.models['WAAM_2D_MECH_BC01_PRE_DTPI']
    show(bc02,ON,ON)
if folder and not heat_archive:
    show(bc02,OFF,OFF)
    export('01_geometry')
    show(bc02,ON,OFF)
    export('02_mesh')
    cell='ACT_L10_B41'
    instance=bc02.rootAssembly.instances['Workpiece']
    leaf=dgm.LeafFromSets(sets=(instance.sets[cell],))
    vp.assemblyDisplay.displayGroup.replace(leaf=leaf)
    vp.assemblyDisplay.meshOptions.setValues(nodeLabels=ON,elementLabels=ON)
    vp.view.fitView()
    vp.view.zoom(zoomFactor=0.75)
    vp.forceRefresh()
    export('03_cell_L10_B41')
    nearby=tuple(instance.sets['ACT_L%02d_B%02d'%(i,j)] for i in range(9,12) for j in range(39,44))
    vp.assemblyDisplay.displayGroup.replace(leaf=dgm.LeafFromSets(sets=nearby))
    vp.assemblyDisplay.meshOptions.setValues(nodeLabels=OFF)
    vp.view.fitView()
    vp.view.zoom(zoomFactor=0.78)
    vp.forceRefresh()
    export('03b_cell_neighbors')
    vp.assemblyDisplay.displayGroup.replace(leaf=dgm.Leaf(leafType=DEFAULT_MODEL))
    vp.assemblyDisplay.meshOptions.setValues(nodeLabels=OFF,elementLabels=OFF)
    show(bc01,ON,ON)
    export('04_BC01')
    show(bc02,ON,ON)
    export('05_BC02')
