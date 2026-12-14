# Gojo & Sukuna FIXED: port for the current Elden Ring

An unofficial update of McKenyu's **Gojo and Sukuna FIXED** mod (Nexus Mods #5112, built for
Elden Ring 1.10.1 in June 2024), ported to the current game, along with some anime-accuracy changes.

- **Game version:** Elden Ring exe 2.7.2.0 (regulation 11730034), with Shadow of the Erdtree.
- **Original mod and all its assets:** McKenyu. This release is a port that uses their work with permission.

## Install

1. Download `gojo-sukuna-fixed-2.7.zip` from [Releases](../../releases) and extract it anywhere.
2. **With [me3](https://github.com/garyttierney/me3):** double-click `gojo-sukuna-fixed.me3`, or run
   `me3 launch -g eldenring --package gojo-sukuna-fixed`.
   **With ModEngine2:** add the `gojo-sukuna-fixed` folder as a mod folder in your `config_eldenring.toml`.
3. Play offline. Mod loaders launch the game without Easy Anti-Cheat.

This mod replaces `regulation.bin`, so it can't be combined with other mods that also replace it.
If you want to keep your normal save untouched, add `savefile = "ER0000_gojo.sl2"` to the `.me3` profile.

## Where to get the items

| Item | Where |
|---|---|
| Six Eyes, Cursed Fingers (weapons) | Twin Maiden Husks, Roundtable Hold |
| Red, Blue, Purple, Dismantle, Divine Flame, Malevolent Shrine, Reverse Cursed Technique, **Cleave** (incantations) | Brother Corhyn, Roundtable Hold. The Twin Maiden Husks also sell them once you've handed over Corhyn's bell bearing. |

In **Memorize Spell**, the incantations are sorted among the healing incantations, near Heal and Great Heal.

## What changed from the original

**Porting fixes**
- Params rebuilt on top of the current regulation, keeping every patch and DLC change, so the game no longer crashes or hangs on load.
- Item names and descriptions moved into the text files the game reads now (`item_dlc02` / `menu_dlc02`), which fixes the `?GoodsName?` labels.
- Shop entries moved to slots the current Roundtable shops actually show.
- Effects merged into the current `sfxbnd_commoneffects`, and the menu icons merged into the current menu files.
- The weapon parts files (`wp_a_1776x`) had a doubled `.dcx` extension, which is now fixed.

**Gameplay changes**
- **Cleave is now an incantation.** You swipe your hand, the way Sukuna does, and a black-and-white flying slash flies out. Each enemy gets cut once and takes heavy stagger plus 10% of their max HP (PvE only). It costs 24 FP and needs 23 Faith.
- **Cleave (Cursed Fingers weapon skill):** one decisive cut (250% scaling, heavy stagger, +10% of the target's max HP) instead of several small ticks.
- **Dismantle:** the flying slash now actually connects (its hitbox was 0.02 and is now 0.4). It reaches 60m and cuts through objects.
- **Malevolent Shrine:** the domain now attacks. For its full ~30 seconds it fires volleys of homing Dismantle slashes at enemies inside it. The original damage buff zone is still there.

## Known limits

- The character animation, behavior and script files are the mod's originals from 1.10.1. They work in testing, but any new player animations added in later patches aren't included in them.
- Not included: the mod's Roundtable training-dummy map edit, and its `00_solo` texture changes.

## Tools

`tools/` contains the scripts used to make the port, for anyone updating it after the next patch.
It needs [WitchyBND](https://github.com/ividyon/WitchyBND) and Nuxe's Elden Ring keys.

- `parammerge.py`: adds the mod's param rows to current vanilla params.
- `tweaks.py`: all the gameplay changes listed above.
- `fmgmerge.py`: merges the mod's text into the current text files.
- `fxrrecolor.py`: makes recoloured (black and white) copies of effects.
- `RegTool.cs`: re-encrypts `regulation.bin`. It sets the version and uses zstd with windowLog 16; a larger window crashes the game on boot.
- `ErExtract.cs`: pulls individual vanilla files out of the game archives.

## Credits

- **McKenyu:** the original Gojo and Sukuna FIXED mod (all models, animations, effects and design).
- **FromSoftware:** Elden Ring.
- **Modding tools:** WitchyBND, Nuxe, SoulsFormats, me3, and the Elden Ring HKS community script.
