from pathlib import Path
p=Path("registration.py")
s=p.read_text().replace('.67,(.022,1.230,.073)','.67,(.012,1.230,.082)').replace('.60,(0,1.068,.033)','.60,(0,1.035,.037)').replace('.84,(0,.022,.019)','.81,(0,.015,0)')
s=s.replace('  ("AX-LUMBAR"', '''  ("AX-CERVICAL","cervical-bones",1.02,(0,1.563,-.032),"atlas to C7 cortical and canal alignment"),
  ("AX-CERVICOTHORACIC","cervicothoracic-bridge",.78,(0,1.397,-.066),"C7 to T4 comparator registration"),
  ("AX-THORACIC","thoracic-bones",.92,(0,1.315,-.082),"T1 to T12 vertebral bodies and longitudinal canal"),
  ("LIMB-SHOULDER-JOINTS","shoulder-girdle",.91,(0,1.343,-.009),"paired shoulder articular comparator"),
  ("LIMB-ELBOW-JOINTS","forearm-arm",1.,(0,0,0),"left and right humeral, ulnar and radial joint-to-wrist stations"),
  ("LIMB-HIP-KNEE","hip-knee-shanks",1.,(0,0,0),"left and right pelvic rim, femoral shaft, tibia/fibula and patella"),
  ("LIMB-HAND-BONES","hand-bones",1.,(0,0,0),"carpal to phalangeal placements at registered body wrists"),
  ("LIMB-FOOT-BONES","foot-bones",1.,(0,0,0),"paired talus, calcaneus and plantar phalangeal placements"),
  ("AX-LUMBAR"''')
q=s.index('        if role in ("spinal","bladder")')
r=s.index('        motor=',q)
s=s[:q]+'''        derived_sources={
            "spinal":("native-c","curved-neural","curved-spinal-organ.10d",True),
            "bladder":("native-a","bladder","bladder-only.10d",False),
            "male-reproductive":("native-b","male-pelvic","male-pelvic-reproductive-organ.10d",True),
            "forearm-arm":("native-c","appendicular","both.10d",True),
            "hip-knee-shanks":("native-c","hip-knee","mounted-hip-knee.10d",True),
            "hand-bones":("native-b","hands","registered-hands.10d",True),
            "foot-bones":("native-b","feet","registered-feet.10d",True),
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
''' +s[r:]
s=s.replace('ROOT/"native-b"/"assembly"','ROOT/"native-c"/"assembly"')
p.write_text(s)
