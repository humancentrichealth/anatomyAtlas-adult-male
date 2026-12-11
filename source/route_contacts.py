from pathlib import Path
from math import dist
from geometry_review import transformed,IndexedSurface
from registration import records
import native_helpers as h
import author as a

def proper_bundle(roles,names,p,q):
    candidate=[]
    for name in names:
        pts,triangles=transformed(roles[name])
        low=[min(x,y)-1e-9 for x,y in zip(p,q)]
        high=[max(x,y)+1e-9 for x,y in zip(p,q)]
        for cell in triangles:
            tri=tuple(pts[i] for i in cell)
            if any(min(v[k] for v in tri)>high[k] or max(v[k] for v in tri)<low[k] for k in range(3)):
                continue
            if h.intersects_segment_triangle(p,q,*tri):
                candidate.append((name,cell))
    return candidate

def verified_path(roles,names,waypoints):
    tested=[]
    for p,q in zip(waypoints,waypoints[1:]):
        hits=proper_bundle(roles,names,p,q)
        tested.append({"fromM":p,"toM":q,"crossedNativeTriangles":[dict(leaf=k,triangle=t) for k,t in hits]})
    return tested


def route():
    roles=records()
    medulla=a.ROOT/"native-g"/"brain"/"export"/"medullary-connection.10d"
    spinal=Path(roles["spinal"]["source"]["path"])
    _,brain_pts,_,_=h.mesh_data(medulla)
    _,cord_pts,_,_=h.mesh_data(spinal)
    ylo=min(p[1] for p in brain_pts)
    yhi=max(p[1] for p in cord_pts)
    def aperture_centroid(vertices,y):
        ring=[q for q in sorted(set(vertices)) if abs(q[1]-y)<8e-6 and abs(q[0])<.009]
        return [sum(q[k] for q in ring)/len(ring) for k in range(3)]
    bc=aperture_centroid(brain_pts,ylo)
    sc=aperture_centroid(cord_pts,yhi)
    bridge=[[0,1.563,-.048],[0,1.573,-.054],[0,1.5816,-.06116],[0,1.591,-.0605],[0,1.605,-.057]]
    neural=verified_path(roles,["osseous-cranium"],bridge)
    urinary_points=[[0,.908,.03145],[0,.912,.03145],[0,.9132,.03145],[0,.917,.03145],
                    [0,.921,.03185],[0,.924,.0355],[0,.927,.046],[0,.930,.055]]
    uro=verified_path(roles,["bladder","male-reproductive"],urinary_points)
    report=dict(brainstemTerminus=h.pin(medulla),spinalTerminus=h.pin(spinal),caudalMedullaryRimCentroidM=bc,
                cranialSpinalRimCentroidM=sc,axialCapGapMm=1000*abs(ylo-yhi),centroidResidualMm=1000*dist(sc,bc),
                sourceBone=h.pin(Path(roles["osseous-cranium"]["source"]["path"])),osseousPortalPath=neural,
                urinaryNeckPath=uro,urinaryTissueSources={k:roles[k]["source"] for k in ("bladder","male-reproductive")},
                scope="Exact native interface witness segments and acquired anatomical terminations. Fluid behaviour, long-term pressure and peripheral axonal conduction are beyond the sampled chart.")
    h.write_json(a.ROOT/"functional-registration-routes.json",report,overwrite=True)
    print("medulla-cord axial cap gap",report["axialCapGapMm"],"centroid",report["centroidResidualMm"])
    print("neural crossings",sum(len(j["crossedNativeTriangles"]) for j in neural),"urinary",sum(len(j["crossedNativeTriangles"]) for j in uro))
if __name__=="__main__":
    route()
