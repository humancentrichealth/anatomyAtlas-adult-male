from pathlib import Path
p=Path("appendicular.py")
s=p.read_text()
s=s.replace('''    text=text.replace('flip!=(side=="left")','flip!=(side=="right")')''','''    text=text.replace('flip!=(side=="left")','flip!=(side=="right")')
    text=text.replace('(70,2.25,-2.1,9,7.2)]','''+"""'''(70,2.25,-2.1,9,7.2),(103,2.6,-1.8,9.9,8.1),
            (143,2.8,-1.15,10.55,8.65),(180,2.6,-.6,11.6,9.7),
            (217,2.,-.3,13.8,10.5),(245,-.9,-.8,15.8,12.2),
            (261,-4.5,-2.,19.,15.6),(272,-8.,-2.95,22.7,19.2),
            (284,-10.2,-3.2,22.,20.0),(294,-12.,-3.8,17.2,16.2),
            (303,-13.7,-4.6,8.4,8.7),(307,-14.,-4.8,.25,.25)]'''""" + ''')''')
s=s.replace('"native-b"/"appendicular"','"native-c"/"appendicular"')
p.write_text(s)
p=Path("lower_articulations.py")
s=p.read_text().replace('"lateral_femoral_condyle","patella"','"lateral_femoral_condyle","femoral_shaft","patella"')
s=s.replace('''        coords=[[adjust(q) for q in ring] for ring in rings]
        rows.append''','''        coords=[[adjust(q) for q in ring] for ring in rings]
        if m[2] in ("tibial_plateau","fibular_head"):
            tibia=m[2]=="tibial_plateau"
            boundary=coords[0] if tibia else coords[-1]
            cx=sum(p[0] for p in boundary)/len(boundary)
            cy=sum(p[1] for p in boundary)/len(boundary)
            cz=sum(p[2] for p in boundary)/len(boundary)
            sign=1 if cx>0 else -1
            stations=([(.104,.097,.78),(.121,.098,.73),(.168,.098,.68),(.216,.097,.74),(.255,.095,.82)]
                      if tibia else [(.084,.124,.47),(.104,.121,.53),(.168,.121,.49),(.216,.12,.51),(.249,.117,.62)])
            add=[[(sign*x+(u-cx)*scale,y+(v-cy)*scale,(cz+(z-cz)*scale)*.95)
                  for u,v,z in boundary] for y,x,scale in stations]
            coords=add+coords if tibia else coords+add[::-1]
        rows.append''')
s=s.replace('"native-b"/"hip-knee"','"native-c"/"hip-knee"')
p.write_text(s)
