"""Port the Gojo & Sukuna mod's param content onto current vanilla params.
Usage: python -I parammerge.py <modDir> <vanDir> <outDir>
Writes merged *.param.xml for touched tables into outDir."""
import sys, os
import xml.etree.ElementTree as ET

# Tables whose new rows are mod content (other "new" rows are leftovers of
# old official data that later patches removed or renumbered).
INCLUDE = ['AtkParam_Pc', 'BehaviorParam_PC', 'Bullet', 'EquipParamGoods',
           'EquipParamWeapon', 'Magic', 'NpcParam', 'PhantomParam',
           'SpEffectParam', 'SpEffectSetParam', 'SpEffectVfxParam',
           'SwordArtsParam', 'WepAbsorpPosParam']
# Old shop entries -> free IDs inside ranges the current game's shops open
# (read from the Roundtable talk scripts):
#   Twin Maiden Husks t600: 101800-101897 (only 101882-101884, 101897 free) -> weapons
#   Brother Corhyn   t351: 100350-100399 (100379+ free)                    -> incantations
SHOP_MOVE = {101890: 101882, 101891: 101883}
SHOP_MOVE.update({101892 + i: 100379 + i for i in range(7)})


def fields(root):
    return [(f.get('name'), f.get('defaultValue')) for f in root.find('fields')]


def resolve(row, flds):
    vals = {n: d for n, d in flds}
    for k, v in row.attrib.items():
        if k not in ('id', 'name'):
            vals[k] = v
    return vals


def make_row(src_row, mod_flds, van_flds, new_id=None):
    vals = resolve(src_row, mod_flds)
    van_names = {n for n, _ in van_flds}
    el = ET.Element('row')
    el.set('id', str(new_id if new_id is not None else src_row.get('id')))
    if src_row.get('name') is not None:
        el.set('name', src_row.get('name'))
    for n, _ in van_flds:
        if n in vals:
            el.set(n, vals[n])  # fields new to the current game keep vanilla default
    dropped = [n for n in vals if n not in van_names]
    return el, dropped


def merge(table, mod_dir, van_dir, out_dir, picker):
    mroot = ET.parse(os.path.join(mod_dir, table + '.param.xml')).getroot()
    vtree = ET.parse(os.path.join(van_dir, table + '.param.xml'))
    vroot = vtree.getroot()
    mf, vf = fields(mroot), fields(vroot)
    vrows = vroot.find('rows')
    used = {int(r.get('id')) for r in vrows}
    new = []
    seen = set()
    for r in mroot.find('rows'):
        res = picker(int(r.get('id')), used)
        if res is None or res in seen:
            continue
        seen.add(res)
        el, dropped = make_row(r, mf, vf, res)
        if dropped:
            print('  %s %s: dropped removed fields %s' % (table, res, dropped))
        new.append(el)
    allrows = list(vrows) + new
    allrows.sort(key=lambda e: int(e.get('id')))  # stable: vanilla duplicates keep order
    for r in list(vrows):
        vrows.remove(r)
    vrows.extend(allrows)
    ET.indent(vtree, space='')
    with open(os.path.join(out_dir, table + '.param.xml'), 'wb') as f:
        f.write(b'\xef\xbb\xbf')
        vtree.write(f, encoding='utf-8', xml_declaration=True)
    print('%-22s +%d rows' % (table, len(new)))


def main():
    mod_dir, van_dir, out_dir = sys.argv[1:4]
    os.makedirs(out_dir, exist_ok=True)
    for t in INCLUDE:
        merge(t, mod_dir, van_dir, out_dir, lambda i, used: None if i in used else i)
    merge('ShopLineupParam', mod_dir, van_dir, out_dir,
          lambda i, used: SHOP_MOVE[i] if i in SHOP_MOVE and SHOP_MOVE[i] not in used else None)


main()
