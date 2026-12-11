from pathlib import Path
p=Path("registration.py")
s=p.read_text().replace('("native-h","bladder"','("native-j","bladder"').replace('("native-f","hip-knee"','("native-j","hip-knee"').replace('("native-e","feet"','("native-j","feet"').replace('ROOT/"native-i"/"assembly"','ROOT/"native-j"/"assembly"')
p.write_text(s)
p=Path("internal_render.py")
s=p.read_text().replace('ALL=a.ROOT/"native-i"/"assembly"','ALL=a.ROOT/"native-j"/"assembly"').replace('target=a.ROOT/"internal-visualization-final"','target=a.ROOT/"internal-visualization-selected"')
p.write_text(s)
p=Path("package.py")
s=p.read_text().replace('else "native-i"','else "native-j"').replace('ROOT/"internal-visualization-final"','ROOT/"internal-visualization-selected"')
s=s.replace('''    extra=[ROOT/k for k in ("native-source-inventory.json","registration-containment-final.json","transition-landmarks.json",
                            "native-scene-readback.json","functional-registration-routes.json")]''','''    extra=[ROOT/k for k in ("native-source-inventory.json","registration-containment-final.json","transition-landmarks.json",
                            "native-scene-readback.json","functional-registration-routes.json","native-contact-screen.json")]''')
s=s.replace('''    preview=h.preview_overlay(RUN,BUNDLE,canonical)''','''    from assembly_readback import proof as composition_readback
    readback=composition_readback(OUT/"registered-visceral-scene.10d",OUT/"constituents",roles)
    h.write_json(RUN/"canonical-scene-reopen.json",readback,overwrite=True)
    preview=h.preview_overlay(RUN,BUNDLE,canonical)''')
s=s.replace('''"semantic-parity.json","hmc-member-sha256.json",''','''"semantic-parity.json","hmc-member-sha256.json","canonical-scene-reopen.json",''')
p.write_text(s)
