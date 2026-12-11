from pathlib import Path
p=Path("registration.py")
s=p.read_text().replace('("native-j","bladder"','("native-k","bladder"').replace('("native-j","feet"','("native-k","feet"').replace('ROOT/"native-j"/"assembly"','ROOT/"native-k"/"assembly"').replace('.64,(0.004,1.237,.060)','.62,(0.,1.237,.057)')
p.write_text(s)
p=Path("package.py")
s=p.read_text().replace('else "native-j"','else "native-k"')
s=s.replace('''    diagnostic=ROOT/"internal-visualization-selected"''','''    native_regions=ROOT/SCENE_REV/"regional-scenes"
    for regional in sorted(native_regions.glob("*")):
        cutfolder=regional/"cuts"/"export"
        native_folder=regional/"assembly"
        for p in sorted(cutfolder.glob("*.json")):
            pack.append(("instantiated-sections/"+p.name,p))
            pack.append(("instantiated-sections/"+regional.name+"-native-input.hmc",native_folder/"source-leaf.hmc"))
    diagnostic=ROOT/"internal-visualization-selected"''')
p.write_text(s)
p=Path("internal_render.py")
s=p.read_text().replace('ALL=a.ROOT/"native-j"/"assembly"','ALL=a.ROOT/"native-k"/"assembly"').replace('"internal-visualization-selected"','"internal-visualization-verified"')
p.write_text(s)
p=Path("package.py")
s=p.read_text().replace('ROOT/"internal-visualization-selected"','ROOT/"internal-visualization-verified"')
p.write_text(s)
