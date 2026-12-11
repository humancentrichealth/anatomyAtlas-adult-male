from pathlib import Path
p=Path("registration.py")
s=p.read_text().replace('.70,(.024,1.244,.044)','.67,(.022,1.230,.073)').replace('.60,(0,1.048,.049)','.60,(0,1.068,.033)').replace('.74,(0,.930,.039)','.74,(0,.927,.067)').replace('.94,(0,.892,.039)','.94,(0,.881,.081)').replace('.98,(0,1.276,-.010)','.94,(0,1.276,-.010)').replace('.88,(0,.012,.007)','.84,(0,.022,.019)')
s=s.replace('  ("AX-RIBS"', '''  ("AX-CRANIUM","osseous-cranium",.83,(0,1.647,-.037),"comparative neurocranial osseous reference"),
  ("LIMB-ELBOW-JOINTS","appendicular-elbow-companion",.67,(0,1.125,-.004),"side-specific anatomical joint comparison only"),
  ("AX-RIBS"''')
s=s.replace('''        motor=[1.,0.,0.,0.,*(-.5*x for x in t),0.]
        result[role]''','''        if role in ("spinal","bladder"):
            derived=ROOT/"native-a"/("curved-neural" if role=="spinal" else "bladder")/"export"/("curved-spinal-organ.10d" if role=="spinal" else "bladder-only.10d")
            if derived.is_file():
                _,vertices,faces,_=h.mesh_data(derived)
                row={**row,"sourceAncestor":row["source"],"source":h.pin(derived),
                     "meshBounds":[[min(q[i] for q in vertices),max(q[i] for q in vertices)] for i in range(3)],
                     "triangleCount":len(faces)}
                if role=="spinal":
                    scale,t=1.,(0.,0.,0.)
                    landmarks="Curved native spinal derivative matches the same-frame cervical theca and cranial medullary endpoint."
        motor=[1.,0.,0.,0.,*(-.5*x for x in t),0.]
        result[role]''')
# Comparative unadjusted elbows need new subject-specific anchors, and stay
# outside the active visceral scene until supplied in a registered module.
s=s.replace('  ("LIMB-ELBOW-JOINTS","appendicular-elbow-companion",.67,(0,1.125,-.004),"side-specific anatomical joint comparison only"),\n','')
s=s.replace('ROOT/"native-a"/"whole"','ROOT/"native-b"/"whole"').replace('ROOT/"native-a"/"assembly"','ROOT/"native-b"/"assembly"')
s=s.replace('provisional-placement-inventory.json','registration-inventory.json')
p.write_text(s)
p=Path("geometry_review.py")
s=p.read_text().replace('a.ROOT/"native-a"/"whole"','a.ROOT/"native-b"/"whole"').replace('provisional-containment.json','registration-containment.json')
p.write_text(s)
