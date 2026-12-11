from pathlib import Path
from math import cos,sin
import json
import native_helpers as h
import author as a
from source_inventory import ROOT

# Native source coordinates and primary chart use metres. Whole-frame
# positive X is anatomical left, Y superior and Z anterior. The table
# records uniform-scale synthetic placement, never donor correspondence.
PLACEMENTS=[
  ("NEURO-BRAIN","brain",.88,(0,1.630,-.011),"cerebral hemispheres and caudal medulla"),
  ("NEURO-SPINAL","spinal",1.19,(0,1.027,-.033),"cord and roots as educational native comparator; curved meningeal integrant separately bound"),
  ("RESP-LUNGS","lungs",.81,(0,1.272,-.010),"left/right lobes, hilar and dependent pleura"),
  ("CARD-HEART","heart",.62,(0.,1.237,.057),"mediastinal heart and base"),
  ("DIG-LIVER-BILE","liver",.60,(-.063,1.124,.023),"predominantly right subdiaphragmatic"),
  ("DIG-STOMACH","stomach",.56,(.064,1.096,.033),"left subdiaphragmatic"),
  ("DIG-INTESTINE","intestines",.60,(0,1.035,.030),"small and large bowel plus inferior distal tract"),
  ("DIG-PANCREAS","pancreas",.69,(-.051,1.092,-.012),"duodenal head at right, splenic tail at left"),
  ("URO-KIDNEY","kidneys",.76,(0,1.107,-.051),"posterior bilateral renal beds and descending ureters"),
  ("URO-LOWER","bladder",.74,(0,.927,.067),"anterior pelvic bladder and lower tract"),
  ("REPRO-MALE","male-reproductive",.94,(0,.881,.081),"intrapelvic prostate/seminal structures with caudal testes"),
  ("AX-CRANIUM","osseous-cranium",.83,(0,1.647,-.037),"comparative neurocranial osseous reference"),
  ("AX-RIBS","costal-cage",.94,(0,1.276,-.010),"parietal costosternal comparison"),
  ("AX-CERVICAL","cervical-bones",1.02,(0,1.563,-.032),"atlas to C7 cortical and canal alignment"),
  ("AX-CERVICOTHORACIC","cervicothoracic-bridge",.78,(0,1.397,-.055),"C7 to T4 comparator registration"),
  ("AX-THORACIC","thoracic-bones",.92,(0,1.315,-.082),"T1 to T12 vertebral bodies and longitudinal canal"),
  ("LIMB-SHOULDER-JOINTS","shoulder-girdle",.81,(0,1.326,-.006),"paired shoulder articular comparator"),
  ("LIMB-ELBOW-JOINTS","forearm-arm",1.,(0,0,0),"left and right humeral, ulnar and radial joint-to-wrist stations"),
  ("LIMB-HIP-KNEE","hip-knee-shanks",1.,(0,0,0),"left and right pelvic rim, femoral shaft, tibia/fibula and patella"),
  ("LIMB-HAND-BONES","hand-bones",1.,(0,0,0),"carpal to phalangeal placements at registered body wrists"),
  ("LIMB-FOOT-BONES","foot-bones",1.,(0,0,0),"paired talus, calcaneus and plantar phalangeal placements"),
  ("AX-LUMBAR","lumbar-bones",.93,(0,1.099,-.072),"lumbar osseous support"),
  ("CARD-ARTERIES","arterial-tree",.77,(0,1.11,-.019),"registered large arterial routes"),
  ("CARD-VEINS","venous-tree",.72,(0,1.17,-.025),"registered large venous and portal routes"),
  ("MUSC-TRUNK","thoracic-muscular-context",.89,(0,1.210,-.003),"donor-neutral trunk teaching morphology, comparative attachment geometry"),
  ("MUSC-LOWER","lower-muscular-context",.81,(0,.015,0),"comparative bilateral limb compartment reference"),
]


def context():
    return json.loads((ROOT/"native-source-inventory.json").read_text(encoding="utf-8-sig"))


def resources(roles):
    return [(role,"10d",Path(row["source"]["path"])) for role,row in roles.items()]


def encode_scene(folder, primary, roles):
    rows=[h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']
    arches=[]
    motors=[]
    for role,data in roles.items():
        key="constituents/"+role+".10d"
        arches.append(f'{{leaf_key:"outputs/{key}",resource:"{role}",taxon_or_class_iri:"{a.IRI}#registered-anatomical-constituent"}}')
        motors.append(f'{{leaf_key:"outputs/{key}",entity_iri:"{a.IRI}#{role}-registered",'
                      f'local_pga_motor:{json.dumps(data["pgaMotor"])},uniform_scale:{data["scale"]}}}')
    rows.append(a.invoke("registered", "manifold.compose_assembly_10d", "{assembly_frame:\"frame\",archetypes:["
                         +",".join(arches)+"],instances:["+ ",".join(motors)+"]}"))
    bank=[f'{{key:"constituents/{k}.10d",kind:"10d",input:"{k}"}}' for k in roles]
    bank+=['{key:"registered-visceral-scene.10d",resource:registered.assembly}']
    rows.append('let mut asset={files:['+','.join(bank)+']};')
    src=folder/"source.vibe"
    h.write_text(src,"\n".join(rows)+"\n")
    args=[]
    for tag,kind,p in [("frame","10d",primary),*resources(roles)]:
        args.extend(("--input",tag,kind,p))
    target=folder/"source-leaf.hmc"
    h.native(folder,["produce","--profile","files","--quality-profile","production16","--source",src,"--out",target,
                     "--export-dir",folder/"export",*args],folder/"produce.log")
    return target


def records():
    inputs=context()
    result={}
    for job,role,scale,t,landmarks in PLACEMENTS:
        row=inputs[job]
        derived_sources={
            "brain":("native-g","brain","brain.10d",True),
            "osseous-cranium":("native-d","vault","vault.10d",True),
            "spinal":("native-g","curved-neural","curved-spinal-organ.10d",True),
            "bladder":("native-k","bladder","bladder-only.10d",True),
            "male-reproductive":("native-f","male-pelvic","male-pelvic-reproductive-organ.10d",True),
            "forearm-arm":("native-f","appendicular","both.10d",True),
            "hip-knee-shanks":("native-j","hip-knee","mounted-hip-knee.10d",True),
            "hand-bones":("native-e","hands","registered-hands.10d",True),
            "foot-bones":("native-k","feet","registered-feet.10d",True),
        }
        if role in derived_sources:
            revision,region,name,absolute=derived_sources[role]
            derived=ROOT/revision/region/"export"/name
            _,vertices,faces,_=h.mesh_data(derived)
            row={**row,"sourceAncestor":row["source"],"source":h.pin(derived),
                 "authoringProvenance":h.pin(derived.parent.parent/"source.vibe"),
                 "meshBounds":[[min(q[i] for q in vertices),max(q[i] for q in vertices)] for i in range(3)],
                 "triangleCount":len(faces)}
            if absolute:
                scale,t=1.,(0.,0.,0.)
            if role=="spinal":
                landmarks="Curved native cord and theca match the registered cervical sections and caudal medullary endpoint. Nerve root detail remains in the unchanged external ancestor reference."
        motor=[1.,0.,0.,0.,*(-.5*x for x in t),0.]
        result[role]={**row,"role":role,"scale":scale,"translationM":t,"pgaMotor":motor,
                      "mappedBoundsM":[[t[i]+scale*x for x in r] for i,r in enumerate(row["meshBounds"])],
                      "registrationLandmarks":landmarks}
    disc=Path("C:/github/synth/production/anatomy-wave30/body-registration/interpubic-disc-male/r1/runs/adult-male-disc-r1/members/interpubic-disc.10d")
    _,verts,faces,_=h.mesh_data(disc)
    t=(0.,.916925,.0898091743)
    bounds=[[min(p[i] for p in verts),max(p[i] for p in verts)] for i in range(3)]
    result["male-interpubic-disc"]=dict(
        job="male-interpubic-registration-constituent",role="male-interpubic-disc",
        assetId="urn:qualia:anatomy:medical-atlas:pelvic:adult-male:interpubic-disc:r1",
        source=h.pin(disc),triangleCount=len(faces),meshBounds=bounds,scale=1.,translationM=t,
        pgaMotor=[1.,0.,0.,0.,*(-.5*q for q in t),0.],
        mappedBoundsM=[[t[i]+x for x in r] for i,r in enumerate(bounds)],
        registrationLandmarks="Retained male superior interpubic fibrocartilage datum exactly at body Y.938 and Z.093 metres.")
    return result


if __name__=="__main__":
    roles=records()
    h.write_json(ROOT/"registration-inventory.json",roles,overwrite=True)
    primary=ROOT/"native-b"/"whole"/"export"/(a.SLUG+".10d")
    encode_scene(ROOT/"native-l"/"assembly",primary,roles)
