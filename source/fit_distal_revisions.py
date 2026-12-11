from pathlib import Path
p=Path("derives.py")
s=p.read_text().replace('(-y-.031)/.025','(-y-.029)/.013').replace('.085+(.3*(gy-.823))','.091+(.23*(gy-.825))').replace('(.94-.12*w)','(.94-.32*w)')
s=s.replace('ROOT/("native-d" if role=="curved-neural" else "native-b")/role','ROOT/("native-d" if role=="curved-neural" else "native-e")/role')
p.write_text(s)
p=Path("appendicular.py")
s=p.read_text().replace('arm_x=271-.28*y','arm_x=271-(.28 if y>0 else .215)*y').replace('depth=-9+.05*y','depth=-9+(.05 if y>0 else -.11)*y').replace('arm_x+.80*x','arm_x+.72*x').replace('"native-c"/"appendicular"','"native-e"/"appendicular"')
p.write_text(s)
p=Path("extremities.py")
s=p.read_text().replace('.346+.42*(abs(x)-.090)+.145*(.885-local)','.344+.27*(abs(x)-.083)+.25*(.885-local)').replace('.014+.51*(z-.018)','.024+.36*(z-.018)').replace('.101+.65*(abs(x)-.076)','.101+.60*(abs(x)-.076)').replace('.004+.605*y','.010+.575*y').replace('"native-b"/which','"native-e"/which')
p.write_text(s)
p=Path("lower_articulations.py")
s=p.read_text().replace('return [.934*x,.453+(y-.467)*(.911-.453)/(.775-.467),.008+.83*z]',
'''gy=.453+(y-.467)*(.911-.453)/(.775-.467)
            sign=1 if x>0 else -1
            gx=.091+.83*(abs(x)-.091)
            return [sign*gx,gy,.008-.38*max(0.,.453-gy)+.75*z]''').replace('(.104,.097,.78)','(.082,.097,.78)').replace('(.084,.124,.47)','(.077,.124,.47)').replace('"native-c"/"hip-knee"','"native-e"/"hip-knee"')
p.write_text(s)
