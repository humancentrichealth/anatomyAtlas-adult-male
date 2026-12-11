from pathlib import Path
import json
import re
p=Path("compartments.py")
s=p.read_text()
i=s.index('if __name__')
s=s[:i]+'''def peritoneal():
    trace=a.OLD.read_text(encoding="utf8")
    line=next(k for k in trace.splitlines() if k.startswith("let cutter_peritoneal "))
    full=json.JSONDecoder().raw_decode(line.split("sections:",1)[1])[0]
    wet=[r for r in full if .938<=r[0][1]<=1.020]
    outer=[]
    for r in wet:
        y=r[0][1]
        cx=sum(q[0] for q in r)/len(r)
        cz=sum(q[2] for q in r)/len(r)
        outer.append([[cx+(x-cx)*1.14,y,cz+(z-cz)*1.14] for x,_,z in r])
    for pos,d in ((0,-.007),(-1,.007)):
        r=outer[pos]
        q=[[x,y+d,z] for x,y,z in r]
        if pos==0:outer.insert(0,q)
        else:outer.append(q)
    rows=[h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']
    for key,data in (("android_pelvic_boundary_crop",outer),("android_peritoneal_dissection",wet)):
        rows.append(a.invoke(key,"manifold.loft","{sections:"+json.dumps(data)+',interpolation:"cubic",samples:2,caps:true}'))
    rows.append(a.invoke("pelvic_interface","manifold.boolean_3d",
        '{a:android_pelvic_boundary_crop,b:android_peritoneal_dissection,op:"difference"}'))
    return fields(rows,"axial-android-peritoneal-dissection","pelvic_interface",a.TARGETS["peritoneal"],
                  [0,1,0,-LEVEL["peritoneal"]],48,.003)


''' +s[i:]
s=s.replace('vibe=thoracic(what) if what in ("right","left") else neural(what=="neural-intact")',
              'vibe=thoracic(what) if what in ("right","left") else peritoneal() if what=="peritoneal" else neural(what=="neural-intact")')
p.write_text(s)
