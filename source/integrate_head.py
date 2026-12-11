from pathlib import Path
p=Path("cap_geometry.py")
s=p.read_text()
i=s.index('from ')
s=s[:i]+'from native_helpers import fs\n'+s[i:]
s=s.replace('path.read_bytes()','fs(path).read_bytes()')
p.write_text(s)
p=Path("registration.py")
s=p.read_text().replace('''"spinal":("native-c","curved-neural"''','''"spinal":("native-d","curved-neural"''')
s=s.replace('''        derived_sources={''','''        derived_sources={
            "brain":("native-d","brain","brain.10d",True),
            "osseous-cranium":("native-d","vault","vault.10d",True),''')
s=s.replace('ROOT/"native-c"/"assembly"','ROOT/"native-d"/"assembly"')
p.write_text(s)
