from pathlib import Path
import re
import json
import native_helpers as h

ROOT=Path(__file__).resolve().parent
ATLAS=Path("C:/github/anatomy/working/medical-atlas")
DISPATCH=ATLAS/"production-wave-80-dispatch"
PACKET=next(r for r in json.loads((DISPATCH/"wave-roster.json").read_text())["rows"] if r["job"]=="ADULT-MALE")
IRI=PACKET["assetId"]
SLUG=IRI.split(":")[-2]
TARGETS=dict(zip(("neural","thoracic","peritoneal"),PACKET["targets"]))
WALL=IRI+"#whole-somatic-and-fascial-tissue"
NEUTRAL=IRI+"#unassigned-whole-sectional-clearances"
h.ASSET_IRI=IRI
h.SLUG=SLUG

OLD=Path("C:/github/synth/production/anatomy-wave62/adult-male-frame-r1/canonical/export/authoring/neural-seal.vibe")
OLDER="urn:qualia:anatomy:medical-atlas:body:adult-reference:adult-male-registered-axial-pelvic-thoracic-and-limb-reference-envelope:r1"
EXACT={"midsagittal-male-whole-body-visceral-axis":[1,0,0,0],
       "coronal-male-thoracoabdominopelvic-compartments":[0,0,1,0],
       "axial-male-thoracic-and-android-pelvic":[0,1,0,-.985],
       "axial-male-thoracic-companion-level":[0,1,0,-1.274]}

def invoke(name,op,args):
    return f'let {name}=capability.invoke("hypermedia.{op}",{args});'

def source():
    traced=OLD.read_text(encoding="utf8")
    exact_part=traced.partition("let sealed_neural")[0]
    old_rig=next(l for l in traced.splitlines() if l.startswith("let rigged"))
    rig=old_rig.replace(OLDER,IRI).replace("sealed_neural.asset","primary.asset")
    for old,new in zip(("male-cranial-spinal-neural-cavity","male-thoracic-pleuropericardial-cavity","male-abdominopelvic-peritoneal-cavity"),TARGETS.values()):
        rig=rig.replace(IRI+"#"+old,new)
    rows=[exact_part,invoke("primary","manifold.seal_sdf_brick_10d",
          f'{{mesh:wall_mesh,entity_iri:"{IRI}",wall_iri:"{WALL}",lumen_iri:"{NEUTRAL}",resolution:56,padding:0.004,narrow_band_voxels:4.0}}'),rig]
    out={SLUG+".10d":"rigged.container_10d",SLUG+".sdfb":"primary.field"}
    for i,(name,plane) in enumerate(EXACT.items()):
        key=f"ctrl{i}"
        rows.append(invoke(key,"manifold.configure_interactive_cutaway","{source:rigged.container_10d,plane_abcd:"+json.dumps(plane)+"}"))
        out[f"controls/{name}.json"]=key+".descriptor"
    return h.file_bank(rows,out)

if __name__=="__main__":
    h.run_source(ROOT/"native-a"/"whole",source())
