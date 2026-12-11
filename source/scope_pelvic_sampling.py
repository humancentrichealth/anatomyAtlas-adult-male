from pathlib import Path
p=Path("package.py")
s=p.read_text()
s=s.replace('''    regions["peritoneal"]=measure.peritoneal(intact_cut)
    for key,r in regions.items():''','''    regions["peritoneal"]=measure.peritoneal(intact_cut)
    regions["peritoneal"]["fieldTopologyLimit"]="Independent replay found a raw positive 46-node route to the exterior that intersects the acquired physical wall twice. The registered occupied-section centroid count applies at the stated axial plane. Anatomical fluid patency remains outside this evidence."
    for key,r in regions.items():''')
p.write_text(s)
