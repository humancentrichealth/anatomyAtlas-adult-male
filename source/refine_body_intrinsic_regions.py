from pathlib import Path
p=Path("lower_articulations.py")
s=p.read_text()
i=s.index('def build():')
s=s[:i]+'''def shank_depth(y):
    ref=[(.077,.010),(.094,.004),(.135,-.006),(.193,-.014),(.252,-.022),
         (.310,-.028),(.361,-.025),(.411,-.011),(.453,.008)]
    if y>=.453:
        return .008
    for p,q in zip(ref,ref[1:]):
        if p[0]<=y<=q[0]:
            return p[1]+(q[1]-p[1])*(y-p[0])/(q[0]-p[0])
    return .010

''' +s[i:]
s=s.replace('.008-.38*max(0.,.453-gy)+.75*z','shank_depth(gy)+.75*z')
s=s.replace('(cz+(z-cz)*scale)*.95','shank_depth(y)+(z-cz)*scale').replace('"native-e"/"hip-knee"','"native-f"/"hip-knee"')
p.write_text(s)
p=Path("appendicular.py")
s=p.read_text().replace('else .215','else .249').replace('"native-e"/"appendicular"','"native-f"/"appendicular"')
p.write_text(s)
p=Path("derives.py")
s=p.read_text().replace('.091+(.23*(gy-.825))','.092+(.42*(gy-.823))').replace('mid+.89*z','mid+(.89-.27*w)*z').replace('else "native-f" if role=="bladder" else "native-e"','else "native-f"')
p.write_text(s)
