from pathlib import Path
p=Path("derives.py")
s=p.read_text()
i=s.index('    outside=native_shape')
j=s.index('    rows=[h.HEADER',i)
s=s[:i]+'''    outside=native_shape([l for l in base["OUTER"] if l[0]>=-15],True)
    opening=native_shape([l for l in base["INNER"] if l[0]>=-15],False)
    from math import sin,cos,pi
    def place(p):
        x,y,z=p
        return [.74*x,.94497+.74*y,.067+.74*z]
    outside=[[place(p) for p in r] for r in outside]
    opening=[[place(p) for p in r] for r in opening]
    def neck(profiles):
        return [[[r1*sin(-2*pi*i/48),y,z+r2*cos(-2*pi*i/48)] for i in range(48)]
                for y,r1,r2,z in profiles]
    outside=neck(((.91313,.00375,.00375,.03145),(.916,.0042,.0041,.03145),
                  (.921,.0052,.0048,.03185),(.924,.0062,.0056,.0355),
                  (.927,.0080,.0078,.046),(.930,.014,.013,.055)))+outside
    opening=neck(((.9128,.00252,.00252,.03145),(.916,.00255,.00255,.03145),
                  (.921,.0029,.0028,.03185),(.924,.0035,.0033,.0355),
                  (.927,.0044,.0043,.046),(.930,.0082,.0075,.055)))+opening
''' +s[j:]
s=s.replace('ROOT/("native-g" if role in ("curved-neural","bladder") else "native-f")',
            'ROOT/("native-g" if role=="curved-neural" else "native-h" if role=="bladder" else "native-f")')
p.write_text(s)
