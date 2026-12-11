from pathlib import Path
p=Path("derives.py")
s=p.read_text()
old='''    outside=native_shape([l for l in base["OUTER"] if l[0]>=-31],True)
    opening=native_shape([l for l in base["INNER"] if l[0]>=-30],False)'''
new='''    outside=native_shape([l for l in base["OUTER"] if l[0]>=-31],True)
    native_inner=[l for l in base["INNER"] if l[0]>=-27]
    inlet=[]
    from math import sin,cos,pi
    for y,r in ((-.034,.00354),(-.032,.00354),(-.031,.00357),(-.029,.005)):
        inlet.append([[r*sin(-2*pi*i/48),y,-.002+r*cos(-2*pi*i/48)] for i in range(48)])
    opening=inlet+native_shape(native_inner,False)
    def place(p):
        x,y,z=p
        f=max(0.,min(1.,(-y-.013)/.018))
        f=f*f*(3-2*f)
        return [.74*x,.93597+.74*y,.067+.74*z-.03407*f]
    outside=[[place(p) for p in r] for r in outside]
    opening=[[place(p) for p in r] for r in opening]'''
assert old in s
s=s.replace(old,new).replace('ROOT/("native-d" if role=="curved-neural" else "native-e")/role',
                     'ROOT/("native-d" if role=="curved-neural" else "native-f" if role=="bladder" else "native-e")/role')
p.write_text(s)
