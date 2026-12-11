from pathlib import Path
p=Path("cranium_registration.py")
s=p.read_text()
s=s.replace('def mapped(role,q):','def mapped(role,q,part="")')
s=s.replace('''    # Exact shift at the lower medulla; smooth return to the broader head
    # chart on approaching the cerebral mantle.''','''    if part=="cerebral_mantle":
        return [.71*x,1.630+.665*y,-.007+.735*z]
    if part=="cerebellum":
        return [.695*x,1.647+.72*y,-.020+.730*z]
    # Exact projected medullary endpoint maps into the osteological
    # foramen aperture; a medullary fit follows its posterior channel.''')
s=s.replace('return [.84*x,1.630+.88*y,-.014+.78*z-.0339*f]',
            'return [.77*x,1.630+.88*y,-.021+.78*z-.0269*f]')
s=s.replace('''        return m[1]+json.dumps([[mapped(role,q) for q in (r[::-1] if role=="vault" else r)]
                                for r in raw],separators=(",",":"))
    prefix,count=re.subn(r'(sections:\\s*)(\\[\\s*\\[\\s*\\[.*?\\]\\s*\\]\\s*\\])',coordinates,prefix,flags=re.S)''','''        part=re.findall(r'let ([a-z_0-9]+)\s*=',m[1])[-1]
        return m[1]+json.dumps([[mapped(role,q,part) for q in (r[::-1] if role=="vault" else r)]
                                for r in raw],separators=(",",":"))
    prefix,count=re.subn(r'(let [a-z_0-9]+\s*=\s*capability\.invoke\("hypermedia\.manifold\.loft"\s*,\s*\{\s*sections:\s*)(\[\s*\[\s*\[.*?\]\s*\]\s*\])',coordinates,prefix,flags=re.S)''')
s=s.replace('a.ROOT/"native-e"/role','a.ROOT/"native-f"/role')
p.write_text(s)
