# patch_gc_colors

patch_gc_colors is a Python script that changes GameCube-edition Ocarina of Time button and cursor colors back to their N64 colors in decompressed ROMs.

The script supports GC-EU, GC-EU-MQ, GC-US, and GC-US-MQ. It restores the N64-style blue A-button colors, green B-button color, red START button color, blue ocarina prompt colors, blue textbox prompt cursor, blue pause-menu cursor, and blue shop cursor.

## Background

The GameCube releases changed several N64 UI colors to match the GameCube controller palette. The most visible examples are the A and B button colors:

| UI element | GC color | N64 color |
|------------|----------|-----------|
| A button | Green | Blue |
| B button | Red | Green |
| START button | Gray | Red |
| Ocarina A prompt | Green/cyan | Blue |
| Textbox prompt cursor | Green/cyan | Blue |
| Pause-menu cursor | Green | Blue |
| Shop cursor | Green | Blue |

These colors are not stored in one shared palette. Some are display-list color commands, some are static color arrays, and some are immediate values or store instructions inside MIPS code. The script patches each known location directly.

## Patch method

The script patches the ROM in place. Each supported ROM profile supplies a build-data signature and a list of expected byte replacements.

For each patch entry, the script stores both versions:

| State | Meaning |
|-------|---------|
| GC | Original GameCube color bytes |
| N64 | Replacement N64 color bytes |

Applying the patch changes GC bytes to N64 bytes. Running with `--reset` changes N64 bytes back to the original GC bytes.

## Patched color groups

Each supported ROM profile has 32 patch entries:

| Group | Patch entries | Description |
|-------|---------------|-------------|
| Static A-button icon | 1 | Changes the A-button display-list color from GC green to N64 blue |
| HUD button setup | 6 | Restores the in-game A and B button HUD colors |
| START button draw color | 1 | Restores the red START button color |
| Quest-status ocarina A prompt | 6 | Restores blue A-button colors in the song display |
| Pause-menu cursors | 7 | Restores blue pause-menu cursor and prompt colors |
| Textbox prompt icon | 3 | Restores the blue blinking prompt icon in dialog boxes |
| Message ocarina A prompt | 4 | Restores blue A-button colors used by message/ocarina prompts |
| Shop cursor | 4 | Restores the blue shop selection cursor, including its pulse animation |

## Text-color limitation

This script does not patch GC color codes that occur inside the game's message text data.

## Supported ROM profiles

The script identifies ROM versions by scanning for build-data signatures.

| Profile | Build date/time | Patch entries |
|---------|-----------------|---------------|
| `gc-us` | `02-12-19 13:28:09` | 32 |
| `gc-us-mq` | `02-12-19 14:05:42` | 32 |
| `gc-eu` | `03-02-21 20:12:23` | 32 |
| `gc-eu-mq` | `03-02-21 20:37:19` | 32 |

## Safety checks

Before writing anything, the script verifies that:

| Check | Purpose |
|-------|---------|
| Build-data signature is present | Selects the correct ROM profile |
| Each patch location matches known GC or N64 bytes | Prevents patching the wrong ROM or unknown edits |
| Already-patched entries are accepted | Makes the script safe to run more than once |
| `--reset` uses stored original GC bytes | Restores the exact original GC color values |
| `--check` writes nothing | Reports the current patch state without modifying the ROM |

If any patch location contains unexpected bytes, the script stops and reports the offset, expected bytes, and found bytes.

## Usage

The ROM is patched in place.

Apply N64 colors:

    python3 patch_gc_colors.py rom.z64

Check patch state without writing:

    python3 patch_gc_colors.py rom.z64 --check

Restore the original GC colors:

    python3 patch_gc_colors.py rom.z64 --reset

Example `--check` output:

    Detected ROM: GC US (gc-us)

    Patch state:
      GC:      32
      N64:     0
      Unknown: 0

## Requirements

Python 3. No external packages required.
