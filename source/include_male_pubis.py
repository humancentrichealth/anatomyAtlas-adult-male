from pathlib import Path
p=Path("registration.py")
s=p.read_text()
marker='''    return result


if __name__'''
insert='''    disc=Path("C:/github/synth/production/anatomy-wave30/body-registration/interpubic-disc-male/r1/runs/adult-male-disc-r1/members/interpubic-disc.10d")
    _,verts,faces,_=h.mesh_data(disc)
    t=(0.,.916925,.0898091743)
    bounds=[[min(p[i] for p in verts),max(p[i] for p in verts)] for i in range(3)]
    result["male-interpubic-disc"]=dict(
        job="male-interpubic-registration-constituent",role="male-interpubic-disc",
        assetId="urn:qualia:anatomy:medical-atlas:pelvic:adult-male:interpubic-disc:r1",
        source=h.pin(disc),triangleCount=len(faces),meshBounds=bounds,scale=1.,translationM=t,
        pgaMotor=[1.,0.,0.,0.,*(-.5*q for q in t),0.],
        mappedBoundsM=[[t[i]+x for x in r] for i,r in enumerate(bounds)],
        registrationLandmarks="Retained male superior interpubic fibrocartilage datum exactly at body Y.938 and Z.093 metres.")
    return result


if __name__'''
assert marker in s
s=s.replace(marker,insert).replace('ROOT/"native-h"/"assembly"','ROOT/"native-i"/"assembly"')
p.write_text(s)
p=Path("internal_render.py")
s=p.read_text().replace('ALL=a.ROOT/"native-h"/"assembly"','ALL=a.ROOT/"native-i"/"assembly"')
p.write_text(s)
p=Path("package.py")
s=p.read_text().replace('else "native-d"','else "native-i"').replace('registeredNativeScene=h.pin(OUT/"registered-visceral-scene.10d"),','registeredNativeScene=h.pin(OUT/"registered-visceral-scene.10d"),')
p.write_text(s)
