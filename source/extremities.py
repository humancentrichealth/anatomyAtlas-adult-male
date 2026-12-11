from pathlib import Path
from ast import literal_eval
import json
import re
import native_helpers as h
import author as a

HAND=Path("C:/github/synth/production/anatomy-wave77/limb-hand-bones-bilateral-r3/canonical-osteological/export/source/native-e-osteological-geometry.vibe")
FOOT=Path("C:/github/synth/production/anatomy-wave77/limb-foot-bones-bilateral-r3/canonical-registered-final/export/authoring/neutral-bones.vibe")


def hand(p):
    x,y,z=p
    local=.885-.423*(y-.032)
    # Source right is +X. Two axis reversals preserve determinant.
    return ((-1 if x>0 else 1)*(.344+.27*(abs(x)-.083)+.25*(.885-local)),
            local,.024+.36*(z-.018))


def foot(p):
    x,y,z=p
    return ((1 if x>0 else -1)*(.101+.60*(abs(x)-.076)),.015+1.174*(z-.00046),.010+.575*y)


def build(which):
    base=HAND if which=="hands" else FOOT
    source=base.read_text(encoding="utf8")
    landmark="let visual=" if which=="hands" else "let physical ="
    prefix=source.partition(landmark)[0]
    assert len(prefix)<len(source)
    def transform(m):
        raw=literal_eval(m[2])
        mapper=hand if which=="hands" else foot
        return m[1]+json.dumps([[mapper(q) for q in (r if which=="hands" else r[::-1])] for r in raw],separators=(",",":"))
    prefix=re.sub(r'(sections:\s*)(\[\[\[.*?\]\]\])',transform,prefix,flags=re.S)
    mesh="whole_hand" if which=="hands" else "bilateral_foot_skeleton_assembly.mesh"
    rows=[prefix,a.invoke("mounted","manifold.compile_10d",f'{{mesh:{mesh},entity_iri:"{a.IRI}#registered-{which}"}}')]
    return h.file_bank(rows,{f"registered-{which}.10d":"mounted"})

if __name__=="__main__":
    import sys
    which=sys.argv[1]
    h.run_source(a.ROOT/"native-k"/which,build(which))
