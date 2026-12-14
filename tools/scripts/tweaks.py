"""Gameplay tweaks applied on top of the merged params (run after parammerge.py).
Usage: python -I tweaks.py <mergedDir> <vanDir>
Edits <mergedDir>/*.param.xml in place."""
import sys, os, copy
import xml.etree.ElementTree as ET

CLEAVE_HP_SPEFFECT = 8000990   # unused in vanilla and in the mod

# table -> {row id: {field: value}}
TWEAKS = {
    'Bullet': {
        # Dismantle: the invisible flying slash. Anime: never misses, long reach,
        # cuts through everything in its path.
        400000225: {'hitRadius': '0.4', 'dist': '60'},
        # Cleave: one decisive cut instead of ~5 small ticks over 0.8 s
        # (0 = each target is hit only once per bullet).
        400000235: {'dmgHitRecordLifeTime': '0'},
        # Malevolent Shrine domain (29.5 s, ~10 m): every 0.6 s it looses a volley
        # of homing Dismantle slashes (new bullet 400000247) at enemies inside it.
        400000201: {'intervalCreateBulletId': '400000247',
                    'intervalCreateTimeMin': '0.6', 'intervalCreateTimeMax': '0.6'},
    },
    'AtkParam_Pc': {
        # Dismantle slashes: slice destructible objects and scenery easily.
        400000255: {'atkObj': '300'},
        # Cleave Slice: one heavy hit that adapts to the target: weapon scaling
        # 75% -> 250%, heavy stagger, plus a % of the target's max HP.
        400000257: {
            'atkPhys': '150',
            **{f: '250' for f in ('atkPhysCorrection', 'atkMagCorrection',
                                  'atkFireCorrection', 'atkThunCorrection',
                                  'atkDarkCorrection')},
            'dmgLevel': '5', 'dmgLevel_vsPlayer': '4', 'atkSuperArmor': '60',
            'spEffectId1': str(CLEAVE_HP_SPEFFECT),
        },
    },
}

# New SpEffect: instant damage equal to 10% of the target's max HP. Modelled
# on vanilla 12780 (one-shot changeHpRate), with the target flags of vanilla
# 1800 (applied by a bullet to enemies, not to players).
NEW_SPEFFECT = {
    'template': 12780,
    'name': '[Sukuna] Cleave - adapts to target (10% max HP)',
    'set': {'changeHpRate': '10', 'effectTargetFriend': '1', 'effectTargetEnemy': '1',
            'effectTargetAI': '1', 'effectTargetLive': '1', 'effectTargetGhost': '1',
            'effectTargetOpposeTarget': '1', 'effectTargetFriendlyTarget': '1'},
}


PHYS_FROM_DARK = {'atkDark': '0', 'atkDarkCorrection': '100', 'spAttribute': '254',
                  'spEffectId0': '-1', 'spEffectId1': '-1', 'spEffectId2': '-1'}
NO_DESTINED_DEATH = {'spEffectId0': '-1', 'spEffectId1': '-1'}

# New "Cleave" incantation, cloned from vanilla Black Blade (7530): Black Blade's
# sweeping cast animation (Magic refType 116) launches a flying slash. Destined
# Death and dark damage are replaced by physical damage and the 10% max HP cut.
# (table, new id, source: 'van' row id or ('merged', id), field overrides)
CLEAVE_ID = 1000580
NEW_ROWS = [
    # the swing itself (hits close targets)
    ('AtkParam_Pc', 400000260, 75300,
     dict(PHYS_FROM_DARK, atkPhys='240', paramdexName='[Sukuna] Cleave incantation - swing')),
    # the flying slash: one clean cut per target that adapts to it
    ('AtkParam_Pc', 400000261, 75301,
     dict(PHYS_FROM_DARK, atkPhys='200', dmgLevel='5', atkSuperArmor='40',
          spEffectId0=str(CLEAVE_HP_SPEFFECT), paramdexName='[Sukuna] Cleave incantation - slash')),
] + [
    # four flying-slash variants (one per swing direction) and their trailing hitboxes;
    # faster, reaches further, and each target is cut only once (dmgHitRecordLifeTime 0)
    ('Bullet', 400000239 + n, 10753000 + 10 * n,
     dict(NO_DESTINED_DEATH, atkId_Bullet='400000261', intervalCreateBulletId=str(400000243 + n),
          dist='30', initVellocity='40', maxVellocity='40', minVellocity='40',
          dmgHitRecordLifeTime='0', paramdexName='[Sukuna] Cleave incantation slash',
          # black/white recolours of Black Blade's slash and hit effects (fxrrecolor.py)
          sfxId_Bullet=str(800000951 + n % 2), sfxId_Hit='800000953'))
    for n in range(4)
] + [
    ('Bullet', 400000243 + n, 10753001 + 10 * n,
     dict(NO_DESTINED_DEATH, atkId_Bullet='400000261', dist='30', dmgHitRecordLifeTime='0',
          paramdexName='[Sukuna] Cleave incantation slash trail'))
    for n in range(4)
] + [
    # Cast animation from vanilla Bestial Sling (6800, refType 38): a bare sideways
    # arm swipe (usable on horseback). Its two bullet slots (the thrown rocks) now
    # fire Cleave's flying slash instead, so only the swipe and the slash remain.
    ('Magic', CLEAVE_ID, 6800,
     dict(paramdexName='[Inc] Cleave', sortId='6035', mp='24', stamina='30', requirementFaith='23',
          iconId='4021', aiUseJudgeId='12000130',
          refId1='400000239', refId2='400000240')),
    ('EquipParamGoods', CLEAVE_ID, ('merged', 1000540), dict(name='[Inc] Cleave', sortId='302025')),
    # Malevolent Shrine's domain slashes: Dismantle's homing slash flurry
    # (400000226: speed 75, reach 10 m, slash effect 800000201), 3 per volley,
    # with a lighter per-hit attack because the domain keeps cutting for ~30 s.
    ('AtkParam_Pc', 400000262, ('merged', 400000255),
     dict(name='[Jujutsu] - Malevolent Shrine Dismantle', atkPhys='60', atkStam='15',
          dmgLevel='1', hitStopTime='0', atkSuperArmor='3')),
    ('Bullet', 400000247, ('merged', 400000226),
     dict(name='[Sukuna] Malevolent Shrine Dismantle', atkId_Bullet='400000262', numShoot='3')),
    # Brother Corhyn's shop, next to the mod's other incantations
    ('ShopLineupParam', 100386, ('merged', 100379),
     dict(name='[Brother Corhyn] Cleave', equipId=str(CLEAVE_ID))),
]


def load(path):
    tree = ET.parse(path)
    return tree, tree.getroot().find('rows')


def save(tree, path):
    ET.indent(tree, space='')
    with open(path, 'wb') as f:
        f.write(b'\xef\xbb\xbf')
        tree.write(f, encoding='utf-8', xml_declaration=True)


def main():
    merged, van = sys.argv[1:3]
    for table, rows in TWEAKS.items():
        path = os.path.join(merged, table + '.param.xml')
        tree, root = load(path)
        byid = {int(r.get('id')): r for r in root}
        fieldnames = {f.get('name') for f in tree.getroot().find('fields')}
        for rid, vals in rows.items():
            for k, v in vals.items():
                assert k in fieldnames, (table, k)
                print('%s %d %s: %s -> %s' % (table, rid, k, byid[rid].get(k, '(default)'), v))
                byid[rid].set(k, v)
        save(tree, path)

    path = os.path.join(merged, 'SpEffectParam.param.xml')
    tree, root = load(path)
    ids = [int(r.get('id')) for r in root]
    assert CLEAVE_HP_SPEFFECT not in ids
    _, vroot = load(os.path.join(van, 'SpEffectParam.param.xml'))
    tmpl = next(r for r in vroot if int(r.get('id')) == NEW_SPEFFECT['template'])
    el = copy.deepcopy(tmpl)
    el.attrib.clear()
    el.set('id', str(CLEAVE_HP_SPEFFECT))
    el.set('name', NEW_SPEFFECT['name'])
    for k, v in tmpl.attrib.items():
        if k not in ('id', 'name'):
            el.set(k, v)
    for k, v in NEW_SPEFFECT['set'].items():
        el.set(k, v)
    rows = sorted(list(root) + [el], key=lambda e: int(e.get('id')))
    for r in list(root):
        root.remove(r)
    root.extend(rows)
    save(tree, path)
    print('SpEffectParam +%d %s' % (CLEAVE_HP_SPEFFECT, dict(el.attrib)))

    for table in dict.fromkeys(t for t, *_ in NEW_ROWS):
        path = os.path.join(merged, table + '.param.xml')
        tree, root = load(path)
        fieldnames = {f.get('name') for f in tree.getroot().find('fields')} | {'name', 'paramdexName'}
        _, vroot = load(os.path.join(van, table + '.param.xml'))
        van_rows = {int(r.get('id')): r for r in vroot}
        rows = list(root)  # list, not dict: vanilla has a few duplicate IDs
        mine = {int(r.get('id')): r for r in rows}
        for t, new_id, src, over in NEW_ROWS:
            if t != table:
                continue
            assert new_id not in mine, (table, new_id)
            tmpl = mine[src[1]] if isinstance(src, tuple) else van_rows[src]
            el = ET.Element('row')
            el.set('id', str(new_id))
            for k, v in tmpl.attrib.items():
                if k != 'id':
                    el.set(k, v)
            for k, v in over.items():
                assert k in fieldnames, (table, k)
                el.set(k, v)
            mine[new_id] = el
            rows.append(el)
            print('%s +%d (from %s)' % (table, new_id, src))
        for r in list(root):
            root.remove(r)
        root.extend(sorted(rows, key=lambda e: int(e.get('id'))))
        save(tree, path)


main()
