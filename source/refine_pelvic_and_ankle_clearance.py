from pathlib import Path
p=Path("derives.py")
s=p.read_text().replace('.94497+.74*y,.074+.74*z','.94497+.65*y,.084+.54*z')
s=s.replace('(.930,.014,.013,.055)','(.930,.014,.013,.062)').replace('(.930,.0082,.0075,.055)','(.930,.0082,.0075,.062)')
s=s.replace('else "native-j" if role=="bladder"','else "native-k" if role=="bladder"')
p.write_text(s)
p=Path("extremities.py")
s=p.read_text().replace('.015+1.215*(z-.00046)','.015+1.174*(z-.00046)').replace('a.ROOT/"native-j"/which','a.ROOT/"native-k"/which')
p.write_text(s)
