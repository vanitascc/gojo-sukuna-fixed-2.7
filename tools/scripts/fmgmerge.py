"""Merge FMG text: add entries the mod has and vanilla lacks.
Usage: python -I fmgmerge.py <modUnpackedDir> <vanUnpackedDir> [--write]
With --write, vanilla *.fmg.xml files are updated in place."""
import sys, os, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import xml.etree.ElementTree as ET

mod_dir, van_dir = sys.argv[1:3]
write = '--write' in sys.argv
for mp in sorted(glob.glob(os.path.join(mod_dir, '*.fmg.xml'))):
    vp = os.path.join(van_dir, os.path.basename(mp))
    if not os.path.exists(vp):
        print('NO VANILLA', os.path.basename(mp)); continue
    m = {int(t.get('id')): (t.text or '') for t in ET.parse(mp).getroot().find('entries')}
    vtree = ET.parse(vp); ents = vtree.getroot().find('entries')
    v = {int(t.get('id')): (t.text or '') for t in ents}
    add = {i: s for i, s in m.items() if i not in v and s not in ('', '%null%')}
    filled = {i: s for i, s in m.items() if i in v and v[i] in ('', '%null%') and s not in ('', '%null%')}
    changed = [i for i in m if i in v and m[i] != v[i] and i not in filled]
    if add or filled or changed:
        print('== %s: +%d new, %d filled-in, %d differing' % (os.path.basename(mp), len(add), len(filled), len(changed)))
        for i, s in list(add.items())[:12] + list(filled.items())[:6]:
            print('   %d: %s' % (i, s.replace('\n', ' ')[:90]))
    if write and (add or filled):
        allv = dict(v); allv.update(add); allv.update(filled)
        for t in list(ents): ents.remove(t)
        for i in sorted(allv):
            e = ET.SubElement(ents, 'text', id=str(i)); e.text = allv[i]
        with open(vp, 'wb') as f:
            f.write(b'\xef\xbb\xbf'); vtree.write(f, encoding='utf-8', xml_declaration=True)
