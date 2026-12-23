# Ourogear EDOPro Expansion

A custom Yu-Gi-Oh! archetype for Project Ignis / EDOPro.

## What is included

- **22 playable custom cards** plus **1 Ourogear Token** database entry.
- Generated `Ourogear.cdb` with names, stats, card text, archetype setcode, and effect prompt strings.
- `script/` with all card Lua scripts plus the shared `ourogear.lua` helper.
- `strings.conf` registering the **Ourogear** archetype name (`0x1f99`).
- `deck/Ourogear-Test.ydk` — a 40-card pure Ourogear test deck with a 15-card Extra Deck.
- A generated `Ourogear.zip` single-file EDOPro expansion package (also uploaded by GitHub Actions as the `Ourogear-EDOPro` build artifact).
- Source data and build/validation tools so the database cannot silently drift away from the scripts.

## Install in EDOPro

### Easiest method

1. Close EDOPro.
2. Build/download `Ourogear.zip`, then copy it into your EDOPro `expansions` folder.
3. Start EDOPro again.
4. Search for `@Ourogear` or `Ourogear` in the deck editor.
5. Copy `deck/Ourogear-Test.ydk` into your normal EDOPro deck folder if you want the supplied test deck.

EDOPro officially reads `.zip` card expansions from the `expansions` folder.

### Unpacked method

Copy these files/folders into EDOPro's `expansions` folder:

```text
Ourogear.cdb
strings.conf
script/
pics/
```

If you already maintain a custom `strings.conf`, merge this line into it instead of overwriting it:

```text
!setname 0x1f99 Ourogear
```

## Ourogear TCG v1.0 banlist

The format uses Project Ignis's October 2026 TCG list (effective October 19, 2026) plus the 13 individual restrictions in `banlist/overrides.json`. The unmodified upstream snapshot is in `banlist/base-tcg-2026-10.txt`. The custom list is separate from the official TCG list, and has no shared limits.

### One-time manual installation

Download [Ourogear-TCG.lflist.conf](https://raw.githubusercontent.com/omega1968/ourogear-edopro/main/lflists/Ourogear-TCG.lflist.conf) (save as a .conf file) into your EDOPro installation's `lflists/` folder. Restart EDOPro and select **Ourogear TCG v1.0** in the deck editor or a locally hosted duel room. Choose a card pool that permits custom cards, and keep deck checks enabled. Both players should have the same card expansion and banlist. Do not expect public servers to support custom cards.

### Automatic banlist updates (recommended)

Close EDOPro and back up `config/configs.json`. If this Ourogear repository is already configured in its `repos` array, add or set its `"lflist_path": "lflists"`, `"should_update": true`, and `"should_read": true` fields; retain its existing data/script paths. Otherwise add the object in [banlist/edopro-repo-entry.json](banlist/edopro-repo-entry.json) as a new entry inside `repos`, preserving other entries and JSON commas. This entry intentionally reads only the banlist, not duplicate card scripts/database. Restart EDOPro and wait for repository synchronization. Select **Ourogear TCG v1.0**. Remove any manually installed duplicate of the same list so there is only one copy.

Future committed banlist updates synchronize via EDOPro's repository updater. The card expansion ZIP still needs to be installed separately as described above. The TCG snapshot is intentionally pinned for reproducible playtesting; a future official TCG change requires reviewing/updating the snapshot and regenerating the list.

The included 40-card pure Ourogear test deck has been adjusted to obey this banlist.

## Build / validation

```bash
python tools/build_cdb.py
python tools/build_banlist.py
python tools/validate.py
python tools/build_package.py
```

GitHub Actions also rebuilds the database, validates all IDs/references, installs Lua 5.3, runs `luac5.3 -p` against every Lua file, then loads the custom scripts through Project Ignis' ocgcore-backed ScriptChecker before building and uploading `Ourogear.zip`.

## Important custom mechanics

The shared `script/ourogear.lua` implements the archetype-specific rules that normal EDOPro Xyz procedures do not provide:

- WIND Machine Tokens and WIND Machine Xyz Monsters can substitute for any required material of an Ourogear Xyz Summon.
- Existing materials of a WIND Machine Xyz used this way transfer to the newly Summoned Ourogear Xyz Monster.
- A Token used as substitute material is consumed, then the top card of the Deck is attached after the successful Xyz Summon for each Token used.
- Ourogear Xyz Monsters can use their Rank as their Level when used as material for a Reptile Ritual Summon.
- Ourogear Tokens cannot be used as Fusion, Synchro, or Link Material.

## Runtime testing note

The repository performs database integrity checks, Lua syntax compilation, and Project Ignis ocgcore script loading automatically. EDOPro itself is still the final authority for duel-state timing and the custom summon procedure. Use [`docs/runtime-test-matrix.md`](docs/runtime-test-matrix.md) for the one-time in-client validation pass covering the custom Xyz procedure, Ritual-from-Deck effects, inherited Xyz-material effects, DoomZ/Mitsurugi compatibility, and Continuous Spell/Trap interactions.
