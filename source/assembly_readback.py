from struct import unpack_from
from pathlib import Path
import author as a
import native_helpers as h
from registration import records


def qhash(iri):
    key=0xcbf29ce484222325
    for c in iri.encode("utf-8"):
        key=((key^c)*0x100000001b3)&0xffffffffffffffff
    return key&0x0fffffffffffffff

def crc32c(data):
    r=0xffffffff
    for b in data:
        r^=b
        for _ in range(8):
            r=(r>>1)^(0x82f63b78 if r&1 else 0)
    return r^0xffffffff

def proof(scene,leaves,roles):
    raw=h.fs(scene).read_bytes()
    table,count=unpack_from("<II",raw,56)
    sections={raw[table+24*i]:h.section_bytes(scene,raw[table+24*i]) for i in range(count)}
    mid=sections[15]
    field={}
    for off in range(112,len(mid),48):
        kind=unpack_from("<H",mid,off+8)[0]
        section=unpack_from("<I",mid,off+20)[0]
        pos,size=unpack_from("<QQ",mid,off+28)
        field.setdefault(kind,[]).append(sections[section][pos:pos+size])
    aref,iovr,inst=field[0x301],field[0x302],field[0x303][0]
    assert len(aref)==len(iovr)==len(roles)==unpack_from("<I",inst,8)[0]
    lex=b"".join(field[0x305])+sections.get(8,b"")
    checked={}
    for i,(name,row) in enumerate(roles.items()):
        p=leaves/(name+".10d")
        key="outputs/constituents/"+name+".10d"
        instance=a.IRI+"#"+name+"-registered"
        r,o=aref[i],iovr[i]
        tag,_,digest_algorithm,kind,_,crc,digest,entity,_,keyhash=unpack_from("<4sHBBII32s16sQQ",r)
        assert tag==b"AREF" and digest_algorithm==2 and kind==2,(name,digest_algorithm,kind)
        assert crc==crc32c(r[:12]+bytes(4)+r[16:])
        native_mid=h.section_bytes(p,15)
        assert entity==native_mid[16:32] and digest.hex()==h.sha(p)==row["source"]["sha256"]
        assert keyhash==qhash("urn:qualia:hmc:entry:"+key) and key.encode() in lex and instance.encode() in lex,(name,keyhash,qhash("urn:qualia:hmc:entry:"+key),key.encode() in lex,instance.encode() in lex)
        assert o[:4]==b"IOVR"
        scale=unpack_from("<f",o,12)[0]
        motor=unpack_from("<8f",o,16)
        rowinst=inst[16+i*64:16+(i+1)*64]
        assert unpack_from("<Q",rowinst)[0]==qhash(instance)
        assert abs(unpack_from("<f",rowinst,20)[0]-scale)<1e-7
        assert max(abs(x-y) for x,y in zip(motor,row["pgaMotor"]))<1e-6 and abs(scale-row["scale"])<1e-6
        assert scale>0 and abs(sum(x*x for x in motor[:4])-1)<1e-6
        checked[name]=dict(slot=i,key=key,nativeSHA256=digest.hex(),nativeStableId=entity.hex(),
                           nativeMotor=motor,nativeScale=scale,registryCRC32CPass=True,nativeEntityIri=instance)
    return dict(scene=h.pin(scene),instanceCount=len(checked),nativeFields=["AREF","IOVR","INST","CBLD"],checks=checked)

if __name__=="__main__":
    import sys
    root=a.ROOT/(sys.argv[1] if len(sys.argv)>1 else "native-d")/"assembly"/"export"
    report=proof(root/"registered-visceral-scene.10d",root/"constituents",records())
    h.write_json(a.ROOT/"native-scene-readback.json",report,overwrite=True)
    print("resolved",report["instanceCount"])



