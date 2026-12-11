import author as a
import native_helpers as h
from registration import records
from geometry_review import transformed,native_containment,physical_inside_overlap,IndexedSurface
from math import dist
from collections import defaultdict

roles=records()
PRIMARY=a.ROOT/"native-b"/"whole"/"export"/(a.SLUG+".10d")

pairs=[
    ("heart","lungs"),("liver","lungs"),("intestines","liver"),("stomach","liver"),
    ("intestines","bladder"),("male-reproductive","bladder"),("kidneys","intestines"),
    ("pancreas","stomach"),("brain","spinal"),("brain","osseous-cranium"),
    ("spinal","osseous-cranium"),("heart","costal-cage"),
]
c=native_containment(PRIMARY,roles)
overlap=physical_inside_overlap(roles,pairs)
h.write_json(a.ROOT/"registration-containment-final.json",dict(primary=h.pin(PRIMARY),coordinates="metres and right-handed placement motors",
             nativeSurfaceContainment=c,pairedNativeTissueOverlap=overlap),overwrite=True)
for k,v in c.items():
    print(k,v,flush=True)
for k,v in overlap.items():
    print(k,v,flush=True)


def pair_nearest(station,left,right,center,radius=.07,slab_y=None):
    pool={}
    for role in (left,right):
        candidate,_=transformed(roles[role])
        pool[role]=[p for p in candidate if dist(p,center)<radius
                    and (slab_y is None or abs(p[1]-slab_y)<.016)]
    l,r=(pool[k] for k in (left,right))
    if not l or not r:
        return dict(stationM=center,finiteLocalVertexSamples=[len(l),len(r)],numericRelationship="native source lacks a surface within claimed station window")
    l=l[::max(1,len(l)//1100)]
    r=r[::max(1,len(r)//1100)]
    gap,u,v=min((dist(p,q),p,q) for p in l for q in r)
    return dict(stationM=center,firstRole=left,otherRole=right,modelSurfacePointSamples=[u,v],
                nearestSampledVertexGapMm=gap*1000,finiteLocalVertexSamples=[len(l),len(r)])


stations={
"brainstem-cord":("brain","spinal",(0,1.5816,-.06116),.035,1.5816),
"cervicothoracic":("cervical-bones","thoracic-bones",(0,1.422,-.05),.065,1.422),
"thoracolumbar":("thoracic-bones","lumbar-bones",(0,1.165,-.080),.065,1.165)}
for sign,side in ((-1,"right"),(1,"left")):
    stations[side+"-shoulder"]=("shoulder-girdle","forearm-arm",(sign*.198,1.358,-.009),.075,1.358)
    stations[side+"-wrist"]=("forearm-arm","hand-bones",(sign*.345,.883,.021),.06,.883)
    stations[side+"-talocrural"]=("hip-knee-shanks","foot-bones",(sign*.106,.083,.032),.065,.083)
proof={key:pair_nearest(key,*vals) for key,vals in stations.items()}
fp,_=transformed(roles["foot-bones"])
for sign,side in ((-1,"right"),(1,"left")):
    pp=min((p for p in fp if p[0]*sign>0),key=lambda p:p[1])
    proof[side+"-plantar-datum"]=dict(plantarMostBoneM=pp,somaticSoleMinYMetres=.008,
                     modeledBoneToGroundVerticalM=pp[1]-.008)
    ee,_=transformed(roles["forearm-arm"])
    elbow=[p for p in ee if p[0]*sign>0 and 1.074<p[1]<1.136]
    proof[side+"-elbow"]=dict(nativeVertexCount=len(elbow),bonesAndCapsulesRole="forearm-arm",
      bodyRigAnchorM=[sign*.271,1.107,-.009],boundsM=[[min(p[k] for p in elbow),max(p[k] for p in elbow)] for k in range(3)])
h.write_json(a.ROOT/"transition-landmarks.json",dict(primary=h.pin(PRIMARY),
             interpretation="Nearest sampled quantified vertex positions in the physically registered assembly. The finite sample need not equal the minimum triangle-to-triangle distance or indicate functional attachment.",
             sourceLeaves={k:v["source"] for k,v in roles.items()},transitionLandmarks=proof),overwrite=True)
for k,v in proof.items():
    print(k,v.get("nearestSampledVertexGapMm",v.get("numericRelationship","native landmarks present")),flush=True)
