from pathlib import Path
p=Path("derives.py")
s=p.read_text().replace("z0=1.4016 if y>.408 else 1.53","z0=(1.5816-1.51252)/(.466-.408) if y>.408 else 1.53")
idx=s.index('if __name__=="__main__"')
s=s[:idx]+'''def urogenital():
    gold=Path("C:/github/synth/production/anatomy-wave74/repro-male-testes-prostate-r2/canonical/export/authoring/primary.vibe")
    traced=gold.read_text(encoding="utf8")
    cut=next(l for l in traced.splitlines() if "seal_sdf_brick_10d" in l)
    mesh=cut.split("mesh:",1)[1].split(",")[0].strip()
    prefix=traced.partition(cut)[0]
    def shape(q):
        x,y,z=q
        gy=.892+.94*y
        w=max(0.,min(1.,(-y-.031)/.025))
        w=w*w*(3-2*w)
        mid=.027+w*(.085+(.3*(gy-.823))-.027)
        return [round((.94-.12*w)*x,10),round(gy,10),round(mid+.89*z,10)]
    def modifier(m):
        return m[1]+json.dumps([[shape(q) for q in ring] for ring in literal_eval(m[2])],separators=(",",":"))
    out=re.sub(r'(sections:\\s*)(\\[\\[\\[.*?\\]\\]\\])',modifier,prefix,flags=re.S)
    rows=[out,a.invoke("integrated_urogenital","manifold.compile_10d",f'{{mesh:{mesh},entity_iri:"{a.IRI}#registered-male-pelvic-reproductive-organ"}}')]
    return h.file_bank(rows,{"male-pelvic-reproductive-organ.10d":"integrated_urogenital"})


'''+s[idx:]
s=s.replace('proxy=curved_spinal() if role=="curved-neural" else bladder()','proxy=curved_spinal() if role=="curved-neural" else urogenital() if role=="male-pelvic" else bladder()').replace('ROOT/"native-a"/role','ROOT/"native-b"/role')
p.write_text(s)
p=Path("render_hybrid.py")
s=p.read_text().replace('d=r/"hardware"','d=r/"hardware-b"').replace('[.12,.14,.18,1]','[0.12,0.14,0.18,1]').replace('{image:view.image}', '{image:view.radiance}')
p.write_text(s)
