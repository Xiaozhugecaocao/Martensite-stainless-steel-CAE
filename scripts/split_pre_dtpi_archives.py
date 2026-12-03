"""Split the signed run_005 input (WAAM_SOURCE) into fresh CAEs under WAAM_MODELS."""
import hashlib
import os
import shutil
import tempfile
from pathlib import Path
from abaqus import Mdb
import assembly, interaction, load, material, mesh, part, section, step

NAMES = ('WAAM_2D_HEAT_PRE_DTPI', 'WAAM_2D_MECH_BC01_PRE_DTPI', 'WAAM_2D_MECH_BC02_PRE_DTPI')
SOURCE_SHA = 'b54e01aa093abd370b93783aba187d75571d42985baade91566bfec97c5a98a5'


def split():
    source = Path(os.environ['WAAM_SOURCE']).resolve()
    root = Path(os.environ['WAAM_MODELS']).resolve()
    outputs = [root/name/(name + '.cae') for name in NAMES]
    for target in outputs:
        if target.exists() or target.with_suffix('.jnl').exists():
            raise FileExistsError(target)
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
        staging = Path(tmp)
        copy = staging/'source.cae'
        shutil.copyfile(source, copy)
        if hashlib.sha256(copy.read_bytes()).hexdigest() != SOURCE_SHA:
            raise ValueError('Input differs from the signed run_005 CAE')
        for name in NAMES:
            db = Mdb()
            try:
                db.openAuxMdb(pathName=str(copy))
                if set(db.getAuxMdbModelNames()) != set(NAMES):
                    raise ValueError('Unexpected source model inventory')
                db.copyAuxMdbModel(fromName=name, toName=name)
                db.closeAuxMdb()
                del db.models['Model-1']
                if list(db.models.keys()) != [name] or db.jobs.keys():
                    raise ValueError('Unexpected archive contents')
                db.saveAs(pathName=str(staging/(name + '.cae')))
            finally:
                db.close()
        for target in outputs:
            (target.parent/'INP'/target.stem).mkdir(parents=True, exist_ok=True)
            for extension in ('.jnl', '.cae'):
                candidate = staging/target.with_suffix(extension).name
                if candidate.exists():
                    candidate.rename(target.with_suffix(extension))
            print('Archived ' + target.name)


split()
