# Gojo & Sukuna FIXED: port for the current Elden Ring

An unofficial update of McKenyu's **Gojo and Sukuna FIXED** mod (Nexus Mods #5112, built for
Elden Ring 1.10.1 in June 2024), ported to the current game, along with some anime-accuracy changes.

- **Game version:** Elden Ring patch 1.17.2, the latest (exe file version 2.7.2.0, regulation 11730034), with Shadow of the Erdtree.
- **Original mod and all its assets:** McKenyu. This release is a port that uses their work with permission.

## Install

Nothing else to install: ModEngine2 is bundled.

> **Download the mod from [Releases](../../releases), not with the green Code button.** This repository
> holds the same files as the release zip, except `gojo-sukuna-fixed/sfx/sfxbnd_commoneffects.ffxbnd.dcx`
> (172.6 MB), which is over GitHub's 100 MB file limit. The mod doesn't work without it, and it is
> only in the release zip.

1. Download `gojo-sukuna-fixed-2.7.zip` from [Releases](../../releases).
2. Open your game folder: in Steam, right-click **ELDEN RING** > **Manage** > **Browse local files**, then open `Game`.
3. Extract everything in the zip into that `Game` folder, next to `eldenring.exe`.
4. Double-click **`launchmod_gojo_sukuna.bat`** to play. The game runs offline with the mod loaded.

To play normally or online again, launch the game from Steam as usual. To uninstall, delete
`gojo-sukuna-fixed`, `launchmod_gojo_sukuna.bat` and `config_gojo_sukuna.toml`.

- **Already use ModEngine2 for other mods?** This mod has its own launcher and config file, so your
  `launchmod_eldenring.bat` and `config_eldenring.toml` are left alone.
- This mod replaces `regulation.bin`, so it can't be combined with other mods that also replace it.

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
- **Cleave (Cursed Fingers weapon skill):** a quick hand swipe, the same as the incantation, instead of the old slow wind-up. It's now one decisive cut (250% scaling, heavy stagger, +10% of the target's max HP) instead of several small ticks.
- **Cursed Fingers heavy attacks and combo finishers:** the original's "Fire Spear" thrusts (heavy and charged heavy attacks, the last hit of both light combos, and two other attacks) are replaced by Sukuna's hand swipe, which fires a black-and-white flying slash. The slash does weapon-scaled physical damage but no % max HP, since these are basic attacks.
- **Dismantle:** the flying slash now actually connects (its hitbox was 0.02 and is now 0.4). It reaches 60m and cuts through objects.
- **Malevolent Shrine:** the domain now attacks. For its full ~30 seconds it fires volleys of homing Dismantle slashes at enemies inside it. The original damage buff zone is still there.

## Known limits

- The character animation, behavior and script files are the mod's originals from 1.10.1. They work in testing, but any new player animations added in later patches aren't included in them.
- Not included: the mod's Roundtable training-dummy map edit, and its `00_solo` texture changes.

## Tools

The scripts used to make the port (param merge, gameplay tweaks, text merge, effect recolour and
`regulation.bin` re-encryption) are in this repository's history, in the first two commits under `tools/`.

## Credits

- **McKenyu:** the original Gojo and Sukuna FIXED mod (all models, animations, effects and design).
- **FromSoftware:** Elden Ring.
- **ModEngine2** (bundled, MIT license; see `LICENSE-ModEngine2.txt`).
- **Modding tools:** WitchyBND, Nuxe, SoulsFormats, me3, and the Elden Ring HKS community script.
