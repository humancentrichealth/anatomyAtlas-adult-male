from pathlib import Path
import json
from math import hypot
import author as a
import native_helpers as h
from cap_geometry import mesh_planes,section_caps
from registration import records

ROOT=a.ROOT

def folder(role):
    return ROOT/"native-b"/role/"export"

def regional(role):
    d=folder(role)
    leaf=next(d.glob("*.10d"))
    section=next((d/"sections").glob("*.json"))
    return leaf,leaf.with_suffix(".sdfb"),section

def load(p):
    return json.loads(h.fs(p).read_text(encoding="utf-8-sig"))

def plane(p):
    return load(p)["plane_abcd"]

def contour_order(leaf,cut):
    loops=mesh_planes(leaf,cut)
    def area(loop):
        return abs(sum(u*w-v*z for (u,v),(z,w) in zip(loop,loop[1:]+loop[:1])))/2e10
    loops.sort(key=area,reverse=True)
    return loops,[area(c) for c in loops]


def inside(point,loop):
    x,z=point
    return sum((a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]
        for a,b in zip(loop,loop[1:]+loop[:1]))%2==1

def axial2(p):
    return p[0]*1e8,p[2]*1e8

def native_caps(role):
    leaf,field,section=regional(role)
    desc=load(section)
    assert h.sha(leaf)==desc["source_sha256"],(role,desc)
    return leaf,field,section,desc,section_caps(field,desc["plane_abcd"])

def established():
    sources={}
    for side in ("right","left"):
        leaf,field,section,desc,raw=native_caps(side)
        loops,areas=contour_order(leaf,desc["plane_abcd"])
        assert len(loops)==2
        tissue=section_caps(field,desc["plane_abcd"],polarity=-1)
        real=sum(inside(axial2(p),loops[1]) for p in raw)
        wall=sum(sum(inside(axial2(p),loop) for loop in loops)%2==1 for p in tissue)
        assert len(raw)==desc["lumen_triangles"] and real>=350 and wall>=200,(side,real,wall)
        sources[side]=dict(leaf=h.pin(leaf),field=h.pin(field),cut=h.pin(section),plane=desc["plane_abcd"],
                          nativePositiveTriangles=len(raw),qualifiedPositiveTriangles=real,qualifiedIntactTissueTriangles=wall,
                          excludedBoundaryTriangles=len(raw)-real,nativeContoursMm2=areas,
                          scope="Registered actual costodiaphragmatic recess of the indicated lung only. Separate left and right physical pleural sacs and separate mediastinal cardiac compartment.")
    leaf,field,section,desc,raw=native_caps("neural-dissection")
    ilo,iff,isc,idc,_=native_caps("neural-intact")
    loops,areas=contour_order(leaf,desc["plane_abcd"])
    original,original_area=contour_order(ilo,idc["plane_abcd"])
    assert len(original)==3 and len(loops)==2
    wall=section_caps(iff,idc["plane_abcd"],polarity=-1)
    genuine=sum(inside(axial2(p),loops[1]) and inside(axial2(p),original[-1]) for p in raw)
    occupied=sum(inside(axial2(p),original[-1]) for p in wall)
    assert len(raw)==desc["lumen_triangles"] and genuine>=350 and occupied>=200
    sources["neural"]=dict(leaf=h.pin(leaf),field=h.pin(field),cut=h.pin(section),plane=desc["plane_abcd"],
                           intact=h.pin(ilo),intactField=h.pin(iff),intactCut=h.pin(isc),
                           nativePositiveTriangles=len(raw),qualifiedPositiveTriangles=genuine,
                           qualifiedIntactTissueTriangles=occupied,excludedBoundaryTriangles=len(raw)-genuine,
                           removedContoursMm2=areas,intactContoursMm2=original_area,
                           scope="Only native cap centroids within the removed pial cord boundary count. Already-patent subarachnoid fluid and field-border triangles are outside the occupied score. Dural and arachnoid apertures stay in the same world chart.")
    return sources

def peritoneal(intact_cut):
    roles=records()
    bowel=roles["intestines"]
    leaf,field,section,desc,raw=native_caps("peritoneal")
    intact=Path(bowel["source"]["path"])
    intact_field=intact.with_suffix(".sdfb")
    s=bowel["scale"]
    dx,dy,dz=bowel["translationM"]
    global_cut=desc["plane_abcd"]
    original=load(intact_cut)
    local=original["plane_abcd"]
    assert abs((-local[3])*s+dy+global_cut[3])<1e-9
    assert original["source_sha256"]==bowel["source"]["sha256"]
    shell,areas=contour_order(leaf,global_cut)
    bowel_loops,bowel_areas=contour_order(intact,local)
    world_bowel=[[(1e8*dx+s*x,1e8*dz+s*z) for x,z in loop] for loop in bowel_loops]
    def physical_occupancy(p):
        return sum(inside(p,loop) for loop in world_bowel)%2==1
    assert len(shell)==2 and len(bowel_loops)>1
    candidates=[axial2(p) for p in raw]
    genuine=sum(inside(p,shell[1]) and physical_occupancy(p) for p in candidates)
    intact_wall=section_caps(intact_field,local,polarity=-1)
    tissue=[(1e8*(dx+s*p[0]),1e8*(dz+s*p[2])) for p in intact_wall]
    occupied=sum(inside(p,shell[1]) and physical_occupancy(p) for p in tissue)
    assert len(raw)==desc["lumen_triangles"] and genuine>=350 and occupied>=200,(genuine,occupied,len(raw))
    return dict(leaf=h.pin(leaf),field=h.pin(field),cut=h.pin(section),plane=global_cut,
                intact=h.pin(intact),intactField=h.pin(intact_field),intactCut=h.pin(intact_cut),intactNativePlane=local,
                nativePositiveTriangles=len(raw),qualifiedPositiveTriangles=genuine,qualifiedIntactTissueTriangles=occupied,
                excludedBoundaryTriangles=len(raw)-genuine,physicalCompartmentContoursMm2=areas,
                intestinalNativeContoursMm2=bowel_areas,scale=s,translationM=[dx,dy,dz],pgaMotor=bowel["pgaMotor"],
                scope="Scores only proven native removed-envelope cap centroids that coincide with registered intestinal wall at the selected plane. Bladder and prostate are separate extraperitoneal anatomy. No free space across bowel lumen or outside the android rim was credited.")

