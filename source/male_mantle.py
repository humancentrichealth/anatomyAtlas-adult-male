from math import atan2,cos,sin,pi,exp
from pathlib import Path
import json
import author as a
import native_helpers as h

ROOT=a.ROOT


def loft(key,stations):
    return a.invoke(key,"manifold.loft","{sections:"+json.dumps(stations,separators=(",",":"))+
                    ',interpolation:"cubic",samples:2,caps:false}')

def center(r):
    return [sum(q[k] for q in r)/len(r) for k in range(3)]

def fan(rows,key,poly):
    rows.append(loft(key+"_old",[poly,[center(poly)]*len(poly)]))
    rows.append(a.invoke(key,"manifold.realize_instances",
        "{instances:{prototype:"+key+"_old,points:[[0,0,0]]}}"))

def mantle(source):
    lines=source.splitlines()
    orig=next(x for x in lines if x.startswith("let thorax_lumbar_pelvis "))
    rings=json.JSONDecoder().raw_decode(orig.split("sections:",1)[1])[0]
    low,top,first,last=1,2,10,18
    ar,br=rings[low:top+1]
    pieces=[loft("pelvic_inferior_span",rings[:low+1]),
            loft("pelvic_superior_span",rings[top:])]
    local=["pelvic_inferior_span","pelvic_superior_span"]
    for j in range(len(ar)):
        if first<=j<last:
            continue
        k=(j+1)%len(ar)
        key=f"pelvic_mantle_link_{j}"
        fan(pieces,key,[ar[j],ar[k],br[k],br[j]])
        local.append(key)
    seam=ar[first:last+1]+br[first:last+1][::-1]
    # Ventral pelvic root turns into a caudal sac. Only the full skin
    # chart is modeled here; gonads remain separate registered native leaves.
    basis=center(seam)
    th=[atan2((q[1]-basis[1])/.023,q[0]/.045) for q in seam]
    def station(y,z,rx,r,ey,ez,lobe):
        return [(rx*cos(t),y+r*sin(t)*ey,z+r*sin(t)*ez+lobe*cos(2*t)) for t in th]
    branch=[seam,station(.862,.097,.036,.019,.87,.49,.0),
            station(.847,.096,.040,.024,.60,.80,.001),
            station(.827,.091,.045,.023,.31,.95,.003),
            station(.811,.088,.043,.020,.10,.99,.004),
            station(.799,.086,.033,.017,.0,1,.003),
            station(.792,.086,.020,.011,.0,1,.002),[(0,.789,.086)]*len(seam)]
    pieces.append(loft("ventral_perineal_extension_raw",branch))
    pieces.append(a.invoke("ventral_perineal_extension","manifold.realize_instances",
                           "{instances:{prototype:ventral_perineal_extension_raw,points:[[0,0,0]]}}"))
    local.append("ventral_perineal_extension")
    profile=next(x for x in lines if x.startswith("let loft_sections "))
    start='{key:"thorax_lumbar_pelvis",mesh:thorax_lumbar_pelvis,shading:"smooth"}'
    assert start in profile
    expanded=','.join(f'{{key:"{k}",mesh:{k},shading:"smooth"}}' for k in local)
    return source.replace(orig,"\n".join(pieces)).replace(profile,profile.replace(start,expanded))

if __name__=="__main__":
    h.run_source(ROOT/"native-b"/"whole",mantle(a.source()))
