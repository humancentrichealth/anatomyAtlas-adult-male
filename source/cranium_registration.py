from pathlib import Path
from ast import literal_eval
import json
import re
import author as a
import native_helpers as h

SKULL=Path("C:/github/synth/production/anatomy-wave79/ax-cranium-fossae-foramina-r5/canonical-final/export/authoring/whole-cranium.vibe")
BRAIN=Path("C:/github/synth/production/anatomy-wave64/neuro-brain-willis-r2/geometry-e-lateral-relief/source.vibe")

def mapped(role,q,part=""):
    x,y,z=q
    if role=="vault":
        return [.988*x,1.619+.94*z,-.011+.82*y]
    if part=="cerebral_mantle":
        return [.71*x,1.630+.665*y,-.007+.735*z]
    if part=="cerebellum":
        return [.695*x,1.647+.72*y,-.020+.730*z]
    # Exact projected medullary endpoint maps into the osteological
    # foramen aperture; a medullary fit follows its posterior channel.
    stations=[(-.055,-.06116),(-.046,-.0605),(-.038,-.059),(-.025,-.056),
              (-.014,-.051),(-.005,-.043)]
    center=stations[-1][1]
    for (u,p),(v,t) in zip(stations,stations[1:]):
        if u<=y<=v:
            center=p+(t-p)*(y-u)/(v-u)
            break
    return [.77*x,1.630+.88*y,center+.77*(z+.017)]


def build(role):
    source=SKULL if role=="vault" else BRAIN
    name="complete_neurocranium_parts.mesh" if role=="vault" else "wall_mesh"
    cut="let whole_physical" if role=="vault" else "let brain_probe"
    prefix=source.read_text(encoding="utf8").partition(cut)[0]
    def coordinates(m):
        raw=literal_eval(m[2])
        part=re.findall(r'let ([a-z_0-9]+)\s*=',m[1])[-1]
        return m[1]+json.dumps([[mapped(role,q,part) for q in (r[::-1] if role=="vault" else r)]
                                for r in raw],separators=(",",":"))
    prefix,count=re.subn(r'(let [a-z_0-9]+\s*=\s*capability\.invoke\("hypermedia\.manifold\.loft"\s*,\s*\{\s*sections:\s*)(\[\s*\[\s*\[.*?\]\s*\]\s*\])',coordinates,prefix,flags=re.S)
    assert count>2,(role,count)
    rows=[prefix,a.invoke("head_leaf","manifold.compile_10d",f'{{mesh:{name},entity_iri:"{a.IRI}#registered-cranial-{role}"}}')]
    if role=="brain":
        rows.append(a.invoke("medulla_leaf","manifold.compile_10d",f'{{mesh:brainstem,entity_iri:"{a.IRI}#registered-medullary-connection"}}'))
    entries={role+".10d":"head_leaf"}
    if role=="brain":
        entries["medullary-connection.10d"]="medulla_leaf"
    return h.file_bank(rows,entries)

if __name__=="__main__":
    import sys
    role=sys.argv[1]
    h.run_source(a.ROOT/"native-g"/role,build(role))


