from pathlib import Path
from ast import literal_eval
import json
import re
import sys
import author as a
import native_helpers as h

ROOT=a.ROOT
LUNGS=Path("C:/github/synth/production/anatomy-wave76/resp-bilateral-five-lobe-lungs-r3/canonical/export/authoring")
SPINAL=Path("C:/github/synth/production/anatomy-wave76/neuro-full-spinal-cord-31-roots-r3/canonical/export/authoring")
PLACEMENTS={"neural":(1.19,(0,1.027,-.033)),
            "thoracic":(.81,(0,1.272,-.010)),
            "peritoneal":(1.,(0,0,0))}
LEVEL={"neural":.408,"thoracic":-.100,"peritoneal":.993}
WRAP={
    "peritoneal":[(.940,.007,.077,.081),(.967,.011,.091,.097),
                  (.985,.015,.101,.102),(1.011,.017,.111,.099),(1.037,.019,.116,.094)],
    "opening":[(.949,.008,.073,.069),(.966,.012,.081,.079),
               (.985,.015,.086,.088),(1.008,.018,.099,.086),(1.022,.019,.104,.084)]
}


def fields(rows,key,mesh,target,plane,res,padding):
    out={}
    tag=key.replace("-","_")
    rows.append(a.invoke("sealed_"+tag,"manifold.seal_sdf_brick_10d",
       f'{{mesh:{mesh},entity_iri:"{a.IRI}#{key}",wall_iri:"{a.IRI}#{key}-tissue",lumen_iri:"{target}",'
       f'resolution:{res},padding:{padding},narrow_band_voxels:4.0}}'))
    rows.append(a.invoke("scored_"+tag,"manifold.configure_interactive_cutaway",
      '{source:sealed_'+tag+'.asset,plane_abcd:'+json.dumps(plane)+'}'))
    out[key+".10d"]="sealed_"+tag+".asset"
    out[key+".sdfb"]="sealed_"+tag+".field"
    out["sections/"+key+".json"]="scored_"+tag+".descriptor"
    return h.file_bank(rows,out)


def retarget_geometry(vibe,scale,translation):
    # Every literal is a native loft station. Shift the station coordinates
    # as a group and retain declared native orientation, profiles and caps.
    def place(match):
        profiles=literal_eval(match[2])
        mapped=[[[round(translation[k]+scale*x,10) for k,x in enumerate(p)]
                 for p in ring] for ring in profiles]
        return match[1]+json.dumps(mapped,separators=(",",":"))
    return re.sub(r'(sections:\s*)(\[\[\[.*?\]\]\])',place,vibe,flags=re.S)


def thoracic(side):
    source=(LUNGS/(side+".vibe")).read_text(encoding="utf-8")
    prefix=re.split(r"\blet sealed\s*=",source)[0]
    scale,shift=PLACEMENTS["thoracic"]
    native=retarget_geometry(prefix,scale,shift)
    y=shift[1]+scale*LEVEL["thoracic"]
    return fields([native],"axial-"+side+"-dependent-pleural-recess","costodiaphragmatic_window.mesh",
                  a.TARGETS["thoracic"],[0,1,0,-y],48,.003)


def neural(intact):
    source=(SPINAL/"thecal.vibe").read_text(encoding="utf8")
    prefix=re.split(r"\blet sealed\s*=",source)[0]
    scale,shift=PLACEMENTS["neural"]
    native=retarget_geometry(prefix,scale,shift)
    if not intact:
        native= native.replace('{key:"cord_outer",mesh:cord_outer},',"")
    y=shift[1]+scale*LEVEL["neural"]
    key="axial-registered-intact-neural-theca" if intact else "axial-registered-neural-theca-dissection"
    return fields([native],key,"chart.mesh",a.NEUTRAL if intact else a.TARGETS["neural"],
                  [0,1,0,-y],48,.003)


def peritoneal():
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
    return fields(rows,"axial-offset-superior-8mm-android-peritoneal-dissection","pelvic_interface",a.TARGETS["peritoneal"],
                  [0,1,0,-LEVEL["peritoneal"]],48,.003)


if __name__=="__main__":
    what=sys.argv[1]
    vibe=thoracic(what) if what in ("right","left") else peritoneal() if what=="peritoneal" else neural(what=="neural-intact")
    h.run_source(ROOT/"native-b"/what,vibe)


