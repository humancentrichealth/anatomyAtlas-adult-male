from pathlib import Path
import json
import native_helpers as h
from struct import unpack_from
ROOT=Path(__file__).resolve().parent
ATLAS=Path("C:/github/anatomy")
ACTIVE=ATLAS/"working/medical-atlas/production-wave-79/active-release.json"
KEYS=("ADULT-MALE","NEURO-BRAIN","NEURO-SPINAL","RESP-LUNGS","CARD-HEART","DIG-LIVER-BILE","DIG-STOMACH",
      "DIG-INTESTINE","DIG-PANCREAS","URO-KIDNEY","URO-LOWER","REPRO-MALE","AX-RIBS","AX-CRANIUM",
      "LIMB-ELBOW-JOINTS","MUSC-TRUNK","MUSC-UPPER","MUSC-LOWER","AX-LUMBAR","CARD-ARTERIES","CARD-VEINS","AX-PELVIS-BASE","AX-CERVICAL","AX-CERVICOTHORACIC","AX-THORACIC","AX-LUMBOSACRAL","LIMB-HAND-BONES","LIMB-FOOT-BONES","LIMB-SHOULDER-JOINTS","LIMB-HIP-KNEE")
def assets():
    all_rows=json.loads(ACTIVE.read_text(encoding="utf-8-sig"))["jobs"]
    result={}
    for job in KEYS:
        row=next(r for r in all_rows if r["job"]==job)
        ref=row["files"]["leaf"]
        path=ATLAS/ref["path"]
        digest=h.pin(path,ref["sha256"])
        _,v,f,b=h.mesh_data(path)

        physical=[[min(p[k] for p in v),max(p[k] for p in v)] for k in range(3)]
        entry=dict(job=job,assetId=row["assetId"],source=digest,triangleCount=len(f),meshBounds=physical,
                   nativeIdentity=h.section_bytes(path,15).hex()[:160],scope=row["scope"])
        result[job]=entry
    return result
if __name__=="__main__":
    r=assets()
    h.write_json(ROOT/"native-source-inventory.json",r,overwrite=True)
    for job,a in r.items():
        print(job,a["triangleCount"],a["meshBounds"],a["nativeIdentity"][:100])



