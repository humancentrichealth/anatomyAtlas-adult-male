from pathlib import Path
import json
import re
import native_helpers as h
import author as a
GOLD=Path("C:/github/synth/production/anatomy-wave79/limb-hip-knee-bilateral-r3/canonical/export/authoring/whole-full-k.vibe")
SELECT=("proximal_femur","acetabular_rim","tibial_plateau","medial_femoral_condyle",
        "lateral_femoral_condyle","femoral_shaft","patella","femoral_trochlea","fibular_head")

def shank_depth(y):
    ref=[(.077,.028),(.094,.022),(.135,-.006),(.193,-.014),(.252,-.022),
         (.310,-.028),(.361,-.025),(.411,-.011),(.453,.008)]
    if y>=.453:
        return .008
    for p,q in zip(ref,ref[1:]):
        if p[0]<=y<=q[0]:
            return p[1]+(q[1]-p[1])*(y-p[0])/(q[0]-p[0])
    return .010

def build():
    text=GOLD.read_text(encoding="utf8")
    rows=[h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']
    nodes=[]
    for line in text.splitlines():
        m=re.match(r'let (left|right)_([a-z0-9_]+) = capability.invoke\("hypermedia.manifold.loft",\{sections:',line)
        if not m or m[2] not in SELECT:
            continue
        key=m[1]+"_"+m[2]
        tail=line[m.end():]
        rings,tail_at=json.JSONDecoder().raw_decode(tail)
        def adjust(q):
            x,y,z=q
            # This analysis module uses an affine station remap through
            # the body-chart acetabular and tibiofemoral anchors.
            gy=.453+(y-.467)*(.911-.453)/(.775-.467)
            sign=1 if x>0 else -1
            gx=.091+.83*(abs(x)-.091)
            return [sign*gx,gy,shank_depth(gy)+.75*z]
        coords=[[adjust(q) for q in ring] for ring in rings]
        if m[2] in ("tibial_plateau","fibular_head"):
            tibia=m[2]=="tibial_plateau"
            boundary=coords[0] if tibia else coords[-1]
            cx=sum(p[0] for p in boundary)/len(boundary)
            cy=sum(p[1] for p in boundary)/len(boundary)
            cz=sum(p[2] for p in boundary)/len(boundary)
            sign=1 if cx>0 else -1
            stations=([(.082,.097,.78),(.121,.098,.73),(.168,.098,.68),(.216,.097,.74),(.255,.095,.82)]
                      if tibia else [(.077,.124,.47),(.104,.121,.53),(.168,.121,.49),(.216,.12,.51),(.249,.117,.62)])
            add=[[(sign*x+(u-cx)*scale,y+(v-cy)*scale,shank_depth(y)+(z-cz)*scale)
                  for u,v,z in boundary] for y,x,scale in stations]
            coords=add+coords if tibia else coords+add[::-1]
        rows.append(line[:m.end()]+json.dumps(coords,separators=(",",":"))+tail[tail_at:])
        nodes.append(key)
    assert len(nodes)==len(SELECT)*2
    rows.append(a.invoke("hip_knee_mount","manifold.sweep_assembly_profile",
                         "{parts:["+','.join(f'{{key:"{x}",mesh:{x}}}' for x in nodes)+"]}"))
    rows.append(a.invoke("osseoarticular_leaf","manifold.compile_10d",
             f'{{mesh:hip_knee_mount.mesh,entity_iri:"{a.IRI}#mounted-hip-knee-osseoarticular-chart"}}'))
    return h.file_bank(rows,{"mounted-hip-knee.10d":"osseoarticular_leaf"})

if __name__=="__main__":
    h.run_source(a.ROOT/"native-j"/"hip-knee",build())
