"""Copy an FXR (WitchyBND XML) under a new ID and recolour it black/white.
Usage: python -I fxrrecolor.py <in.fxr.xml> <out.fxr.xml> <newId> [oldRef=newRef ...]

Colour rule (for every Color property): strongly tinted colours (the red of
Black Blade) become near-black, already whitish colours become white, keeping
each colour's brightness and alpha. Reference remaps point the copy at other
recoloured copies (child effects spawned by Action 132 and the ReferenceList)."""
import sys
import xml.etree.ElementTree as ET

XSI = 'http://www.w3.org/2001/XMLSchema-instance'
ET.register_namespace('xsi', XSI)
ET.register_namespace('xsd', 'http://www.w3.org/2001/XMLSchema')

DARK = 0.12      # brightness kept by colours that turn black
SAT_LIMIT = 0.5  # saturation above which a colour turns black


def recolor(rgba):
    r, g, b, a = rgba
    m, n = max(r, g, b), min(r, g, b)
    if m <= 0:
        return rgba
    v = m * DARK if (m - n) / m > SAT_LIMIT else m
    return [v, v, v, a]


def main():
    src, dst, new_id = sys.argv[1:4]
    remap = dict(a.split('=') for a in sys.argv[4:])
    tree = ET.parse(src)
    root = tree.getroot()
    root.find('Id').text = new_id
    root.find('filename').text = 'f%09d.fxr' % int(new_id)
    props = 0
    for p in root.iter('Property'):
        if p.get('PropertyType') != 'Color':
            continue
        f = p.find('Fields')
        kids = list(f)
        if not kids:
            continue
        if kids[0].tag == 'Int':          # keyframed: n, 8 floats, n times, n RGBA
            n = int(kids[0].get('Value'))
            floats = kids[1:]
            assert len(floats) == 8 + 5 * n, (src, len(floats), n)
            groups = [floats[0:4], floats[4:8]] + [floats[8 + n + 4 * i: 12 + n + 4 * i] for i in range(n)]
        else:                              # constant: one RGBA
            assert len(kids) == 4, (src, len(kids))
            groups = [kids]
        for grp in groups:
            vals = recolor([float(e.get('Value')) for e in grp])
            for e, v in zip(grp, vals):
                e.set('Value', repr(round(v, 7)))
        props += 1
    refs = 0
    for e in root.iter('Int'):
        if e.get('Value') in remap:
            e.set('Value', remap[e.get('Value')]); refs += 1
    for e in root.iter('int'):
        if e.text in remap:
            e.text = remap[e.text]; refs += 1
    with open(dst, 'wb') as fh:
        fh.write(b'\xef\xbb\xbf')
        tree.write(fh, encoding='utf-8', xml_declaration=True)
    print('%s -> %s: %d colour properties recoloured, %d references remapped' % (src, new_id, props, refs))


main()
