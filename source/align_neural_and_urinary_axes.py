from pathlib import Path
p=Path("cranium_registration.py")
s=p.read_text()
i=s.index('    f=max(0.')
j=s.index('\n\ndef build',i)
s=s[:i]+'''    stations=[(-.055,-.06116),(-.046,-.0605),(-.038,-.059),(-.025,-.056),
              (-.014,-.051),(-.005,-.043)]
    center=stations[-1][1]
    for (u,p),(v,t) in zip(stations,stations[1:]):
        if u<=y<=v:
            center=p+(t-p)*(y-u)/(v-u)
            break
    return [.77*x,1.630+.88*y,center+.77*(z+.017)]
''' +s[j:]
s=s.replace('a.ROOT/"native-f"/role','a.ROOT/"native-g"/role')
p.write_text(s)
p=Path("derives.py")
s=p.read_text()
s=s.replace('return [round(1.19*x,10),round(y,10),round(center+1.19*z,10)]',
'''    mantle=1.-.32*max(0.,min(1.,(y-1.558)/.021))
    return [round(1.19*mantle*x,10),round(y,10),round(center+1.19*mantle*z,10)]'''.lstrip())
s=s.replace('.93597+.74*y','.94497+.74*y')
s=s.replace('''    outside=[[place(p) for p in r] for r in outside]
    opening=[[place(p) for p in r] for r in opening]''','''    outside=[[place(p) for p in r] for r in outside]
    opening=[[place(p) for p in r] for r in opening]
    external_neck=[]
    for y,r1,r2,z in ((.91313,.0040,.0040,.03145),(.915,.0044,.0043,.03145),
                      (.918,.0050,.0048,.03145),(.9204,.0061,.0056,.03145)):
        external_neck.append([[r1*sin(-2*pi*i/48),y,z+r2*cos(-2*pi*i/48)] for i in range(48)])
    internal_neck=[]
    for y,r in ((.9128,.00252),(.9146,.00254),(.917,.00258),(.9208,.00261)):
        internal_neck.append([[r*sin(-2*pi*i/48),y,.03145+r*cos(-2*pi*i/48)] for i in range(48)])
    outside=external_neck+outside
    opening=internal_neck+[r for r in opening if r[0][1]>.921]''')
s=s.replace('ROOT/("native-d" if role=="curved-neural" else "native-f")','ROOT/("native-g" if role in ("curved-neural","bladder") else "native-f")')
p.write_text(s)
