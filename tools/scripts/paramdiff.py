"""Diff two WitchyBND-unpacked regulation folders (mod vs vanilla).
Usage: python -I paramdiff.py <modDir> <vanDir> <outJson>
Resolves omitted (default) cells using each file's own field defaults."""
import sys, os, json, glob
import xml.etree.ElementTree as ET


def load(path):
    root = ET.parse(path).getroot()
    defaults = {}
    order = []
    for f in root.find('fields'):
        n = f.get('name')
        defaults[n] = f.get('defaultValue')
        order.append(n)
    rows = {}
    for r in root.find('rows'):
        rid = int(r.get('id'))
        vals = dict(defaults)
        for k, v in r.attrib.items():
            if k != 'id':
                vals[k] = v
        # duplicate IDs exist in some params; keep a list
        rows.setdefault(rid, []).append(vals)
    return order, rows


def main():
    mod_dir, van_dir, out = sys.argv[1:4]
    report = {}
    for mp in sorted(glob.glob(os.path.join(mod_dir, '*.param.xml'))):
        name = os.path.basename(mp)[:-len('.param.xml')]
        vp = os.path.join(van_dir, os.path.basename(mp))
        if not os.path.exists(vp):
            report[name] = {'error': 'no vanilla table'}
            continue
        morder, mrows = load(mp)
        vorder, vrows = load(vp)
        added_fields = [f for f in vorder if f not in morder]
        removed_fields = [f for f in morder if f not in vorder]
        added, changed, only_van = [], [], []
        for rid, ml in mrows.items():
            if rid not in vrows:
                added.append(rid)
                continue
            vl = vrows[rid]
            for i, mv in enumerate(ml):
                vv = vl[i] if i < len(vl) else None
                if vv is None:
                    added.append(rid)
                    continue
                diffs = {k: [mv[k], vv.get(k)] for k in mv if k in vv and mv[k] != vv[k]}
                if diffs:
                    changed.append({'id': rid, 'idx': i, 'diffs': diffs})
        only_van = [rid for rid in vrows if rid not in mrows]
        report[name] = {
            'mod_rows': sum(len(v) for v in mrows.values()),
            'van_rows': sum(len(v) for v in vrows.values()),
            'added': sorted(added), 'changed': changed, 'only_vanilla': len(only_van),
            'added_fields': added_fields, 'removed_fields': removed_fields,
        }
    with open(out, 'w') as f:
        json.dump(report, f)
    print('%-40s %7s %7s %7s %7s' % ('table', 'mod', 'van', 'added', 'changed'))
    for n, r in report.items():
        if 'error' in r:
            print(n, r['error']); continue
        if r['added'] or r['changed']:
            print('%-40s %7d %7d %7d %7d' % (n, r['mod_rows'], r['van_rows'], len(r['added']), len(r['changed'])))


main()
