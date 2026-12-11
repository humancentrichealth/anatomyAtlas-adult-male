from pathlib import Path
import os
import native_helpers as h
import author as world

GOLD=Path("C:/github/synth/production/anatomy-wave79/limb-elbow-joints-bilateral-r4/author.py")
ROOT=world.ROOT

def build_appendicular():
    text=GOLD.read_text(encoding="utf8")
    text=text.replace('ROOT=Path(__file__).resolve().parent','ROOT=Path(__file__).resolve().parent')
    i=text.index('def transform(')
    j=text.index('def mm(',i)
    text=text[:i]+'''def transform(p,side):
    x,y,z=p
    s=1 if side=="left" else -1
    longitudinal=y*.90
    arm_x=271-(.28 if y>0 else .249)*y
    depth=-9+(.05 if y>0 else -.11)*y
    return s*(arm_x+.72*x),1107+longitudinal,depth+.86*z
'''+text[j:]
    text=text.replace('flip!=(side=="left")','flip!=(side=="right")')
    text=text.replace('(70,2.25,-2.1,9,7.2)]','''(70,2.25,-2.1,9,7.2),(103,2.6,-1.8,9.9,8.1),
            (143,2.8,-1.15,10.55,8.65),(180,2.6,-.6,11.6,9.7),
            (217,2.,-.3,13.8,10.5),(245,-.9,-.8,15.8,12.2),
            (261,-4.5,-2.,19.,15.6),(272,-8.,-2.95,22.7,19.2),
            (284,-10.2,-3.2,22.,20.0),(294,-12.,-3.8,17.2,16.2),
            (303,-13.7,-4.6,8.4,8.7),(307,-14.,-4.8,.25,.25)]''')
    context={"__name__":"body_derived_elbows","__file__":str(ROOT/"appendicular.py")}
    exec(compile(text,str(GOLD),"exec"),context)
    context["IRI"]=world.IRI+"#mounted-elbow-compartments"
    h.SLUG=world.SLUG
    h.ASSET_IRI=world.IRI
    os.environ["ELBOW_HR_CAPSULE"]="1"
    return context["build"]("both")

if __name__=="__main__":
    h.run_source(ROOT/"native-f"/"appendicular",build_appendicular())
