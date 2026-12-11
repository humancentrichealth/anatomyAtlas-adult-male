from pathlib import Path
import json
import re
from ast import literal_eval
from bisect import bisect_right
import author as a
import native_helpers as h
import compartments as c

ROOT=a.ROOT
BLADDER=Path("C:/github/synth/production/anatomy-wave61/uro-bladder-trigone-r2/canonical/export/authoring/source.vibe")
AXIS=[(.875,-.061),(.93,-.068),(1.00,-.079),(1.08,-.072),(1.15,-.074),(1.22,-.091),
      (1.29,-.086),(1.35,-.072),(1.42,-.042),(1.47,-.034),(1.51252,-.033),(1.552,-.032),(1.5816,-.06116)]
YS=[p[0] for p in AXIS]

def registered(q):
    x,y,z=q
    # Preserve the prior local cervical interface transform exactly at
    # y=.408 and align the cranial endpoint to the medullary reference.
    z0=(1.5816-1.51252)/(.466-.408) if y>.408 else 1.53
    y=1.51252+z0*(y-.408)
    i=min(len(AXIS)-2,max(0,bisect_right(YS,y)-1))
    p,r=AXIS[i:i+2]
    center=p[1]+(r[1]-p[1])*(y-p[0])/(r[0]-p[0])
    mantle=1.-.32*max(0.,min(1.,(y-1.558)/.021))
    return [round(1.19*mantle*x,10),round(y,10),round(center+1.19*mantle*z,10)]

def curved_spinal():
    original=(c.SPINAL/"primary.vibe").read_text(encoding="utf-8")
    parts=("cord_outer","central_ependyma","dura_exterior","arachnoid_interface",
           "rostral_dissection_dural_rim","caudal_s2_dissection_dural_rim")
    elements=[line for line in original.splitlines() if line.startswith(tuple("let "+k+" " for k in parts))]
    assert len(elements)==len(parts)
    assembly=a.invoke("chart","manifold.sweep_assembly_profile","{parts:["+
                     ",".join(f'{{key:"{k}",mesh:{k}}}' for k in parts)+"]}")
    plain="\n".join([h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];',*elements,assembly])
    def map_section(m):
        rings=literal_eval(m[2])
        return m[1]+json.dumps([[registered(q) for q in ring] for ring in rings],separators=(",",":"))
    mapped=re.sub(r'(sections:\s*)(\[\[\[.*?\]\]\])',map_section,plain,flags=re.S)
    lines=[mapped,a.invoke("curve_leaf","manifold.compile_10d",f'{{mesh:chart.mesh,entity_iri:"{a.IRI}#registered-curved-spinal-organ"}}')]
    return h.file_bank(lines,{"curved-spinal-organ.10d":"curve_leaf"})


def original_variables(text):
    return [(line.split()[1],line) for line in text.splitlines() if line.startswith("let ") and "manifold.loft" in line]


def bladder():
    from runpy import run_path
    base=run_path(str(BLADDER.parents[3]/"author.py"))
    native_shape=base["bladder_sections"]
    outside=native_shape([l for l in base["OUTER"] if l[0]>=-15],True)
    opening=native_shape([l for l in base["INNER"] if l[0]>=-15],False)
    from math import sin,cos,pi
    def place(p):
        x,y,z=p
        return [.74*x,.94497+.65*y,.084+.54*z]
    outside=[[place(p) for p in r] for r in outside]
    opening=[[place(p) for p in r] for r in opening]
    def neck(profiles):
        return [[[r1*sin(-2*pi*i/48),y,z+r2*cos(-2*pi*i/48)] for i in range(48)]
                for y,r1,r2,z in profiles]
    outside=neck(((.91313,.00375,.00375,.03145),(.916,.0042,.0041,.03145),
                  (.921,.0052,.0048,.03185),(.924,.0062,.0056,.0355),
                  (.927,.0080,.0078,.046),(.930,.014,.013,.062)))+outside
    opening=neck(((.9128,.00252,.00252,.03145),(.916,.00255,.00255,.03145),
                  (.921,.0029,.0028,.03185),(.924,.0035,.0033,.0355),
                  (.927,.0044,.0043,.046),(.930,.0082,.0075,.062)))+opening
    rows=[h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']
    for k,profile in (("vesical_outer_wall",outside),("bladder_cavity",opening)):
        rows.append(a.invoke(k,"manifold.loft","{sections:"+json.dumps(profile)+',interpolation:"cubic",samples:2,caps:true}'))
    rows.append(a.invoke("bladder_wall","manifold.boolean_3d",'{a:vesical_outer_wall,b:bladder_cavity,op:"difference"}'))
    rows.append(a.invoke("bladder_leaf","manifold.compile_10d",f'{{mesh:bladder_wall,entity_iri:"{a.IRI}#registered-bladder-only"}}'))
    return h.file_bank(rows,{"bladder-only.10d":"bladder_leaf"})


def urogenital():
    gold=Path("C:/github/synth/production/anatomy-wave74/repro-male-testes-prostate-r2/canonical/export/authoring/primary.vibe")
    traced=gold.read_text(encoding="utf8")
    cut=next(l for l in traced.splitlines() if "seal_sdf_brick_10d" in l)
    mesh=traced.partition(cut)[2].split("mesh:",1)[1].split(",")[0].strip()
    prefix=traced.partition(cut)[0]
    def shape(q):
        x,y,z=q
        gy=.892+.94*y
        w=max(0.,min(1.,(-y-.029)/.013))
        w=w*w*(3-2*w)
        mid=.027+w*(.092+(.42*(gy-.823))-.027)
        return [round((.94-.32*w)*x,10),round(gy,10),round(mid+(.89-.27*w)*z,10)]
    def modifier(m):
        return m[1]+json.dumps([[shape(q) for q in ring] for ring in literal_eval(m[2])],separators=(",",":"))
    out=re.sub(r'(sections:\s*)(\[\[\[.*?\]\]\])',modifier,prefix,flags=re.S)
    rows=[out,a.invoke("integrated_urogenital","manifold.compile_10d",f'{{mesh:{mesh},entity_iri:"{a.IRI}#registered-male-pelvic-reproductive-organ"}}')]
    return h.file_bank(rows,{"male-pelvic-reproductive-organ.10d":"integrated_urogenital"})


if __name__=="__main__":
    import sys
    role=sys.argv[1]
    proxy=curved_spinal() if role=="curved-neural" else urogenital() if role=="male-pelvic" else bladder()
    h.run_source(ROOT/("native-g" if role=="curved-neural" else "native-k" if role=="bladder" else "native-f")/role,proxy)


