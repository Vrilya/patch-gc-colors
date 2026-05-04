#!/usr/bin/env python3
"""
patch_gc_colors.py - Changes GameCube-edition OoT button and cursor
colors back to their N64 colors in decompressed GC ROMs.

Usage:
  python3 patch_gc_colors.py <rom_file>
  python3 patch_gc_colors.py <rom_file> --reset
  python3 patch_gc_colors.py <rom_file> --check

Supported ROMs:
  GC US, GC US MQ, GC EU, GC EU MQ
"""

import argparse
from dataclasses import dataclass
import sys


@dataclass(frozen=True)
class Patch:
    name: str
    offset: int
    gc: bytes
    n64: bytes


def h(hex_text):
    return bytes.fromhex(hex_text)


def patch(name, offset, gc, n64):
    return Patch(name=name, offset=offset, gc=h(gc), n64=h(n64))


def icon_patch(offset):
    return patch(
        "icon_item_static A button display-list color",
        offset,
        "FA00000000FF64FF",
        "FA0000000064FFFF",
    )


def start_patch(offset):
    return patch(
        "START button draw color",
        offset,
        "3C01787834217800",
        "3C01C80034210000",
    )


def quest_patches(overlay_start):
    return [
        patch("Quest ocarina A color, played-song loop 1", overlay_start + 0x17C0, "3C0A50FF", "3C0A5096"),
        patch("Quest ocarina A color, played-song loop 1", overlay_start + 0x17C4, "354A9600", "354AFF00"),
        patch("Quest ocarina A color, song prompt", overlay_start + 0x1AA0, "3C0950FF", "3C095096"),
        patch("Quest ocarina A color, song prompt", overlay_start + 0x1AA4, "352996C8", "3529FFC8"),
        patch("Quest ocarina A color, played-song loop 2", overlay_start + 0x1D8C, "3C0A50FF", "3C0A5096"),
        patch("Quest ocarina A color, played-song loop 2", overlay_start + 0x1D94, "354A9600", "354AFF00"),
    ]


def textbox_prompt_patches(base):
    return [
        patch(
            "Textbox prompt icon prim flash colors",
            base,
            "000000C80050003200FF0082",
            "0000005000C80032008200FF",
        ),
        patch(
            "Textbox prompt icon env flash colors",
            base + 0x0C,
            "000000000000000000FF0082",
            "0000000000000000008200FF",
        ),
        patch(
            "Textbox prompt icon initial color",
            base + 0x18,
            "0000000000C8000000500000000C0000",
            "000000000050000000C80000000C0000",
        ),
    ]


def message_ocarina_button_a_patches(data_base, reset_green, reset_green_gc, reset_green_n64,
                                     reset_blue, reset_blue_gc, reset_blue_n64):
    return [
        patch("Message ocarina A reset green store", reset_green, reset_green_gc, reset_green_n64),
        patch("Message ocarina A reset blue store", reset_blue, reset_blue_gc, reset_blue_n64),
        patch(
            "Message ocarina A prim flash colors",
            data_base,
            "005000FF0096006400FF00C8",
            "0050009600FF006400C800FF",
        ),
        patch(
            "Message ocarina A env flash colors",
            data_base + 0x0C,
            "000A000A000A003200FF0032",
            "000A000A000A0032003200FF",
        ),
    ]


def pause_cursor_patches(color_offsets, prompt_pairs):
    patches = []
    for index, offset in enumerate(color_offsets, 1):
        patches.append(
            patch(
                f"Pause menu cursor blue flash color {index}",
                offset,
                "000000FF0032",
                "0000003200FF",
            )
        )

    for index, (high_offset, low_offset) in enumerate(prompt_pairs, 1):
        patches.extend(
            [
                patch(
                    f"Pause menu prompt cursor color {index} high word",
                    high_offset,
                    "3C0164FF",
                    "3C016464",
                ),
                patch(
                    f"Pause menu prompt cursor color {index} low word",
                    low_offset,
                    "34216400",
                    "3421FF00",
                ),
            ]
        )

    return patches


def shop_cursor_patches(anim_green, anim_blue, init_green, init_blue):
    return [
        patch("Shop cursor pulse green calculation", anim_green, "006A5823", "01AA5823"),
        patch("Shop cursor pulse blue store", anim_blue, "AC8F0234", "AC990234"),
        patch("Shop cursor initial green store", init_green, "AE030230", "AE0F0230"),
        patch("Shop cursor initial blue store", init_blue, "AE0F0234", "AE030234"),
    ]


def construct_patches_us(base):
    return [
        patch("HUD B button red immediate", base + 0x04, "240E00FF", "240E0000"),
        patch("HUD B button green immediate", base + 0x10, "2403001E", "24030096"),
        patch("HUD A button green immediate", base + 0x24, "240F00C8", "240F005A"),
        patch("HUD B button blue store", base + 0x30, "A72307EE", "A72007EE"),
        patch("HUD A button blue immediate", base + 0x38, "24190032", "241900FF"),
        patch("HUD A button red store", base + 0x5C, "A5C00AC0", "A5CF0AC0"),
    ]


def construct_patches_eu(base):
    return [
        patch("HUD B button red immediate", base + 0x04, "240C00FF", "240C0000"),
        patch("HUD B button green immediate", base + 0x10, "2403001E", "24030096"),
        patch("HUD A button green immediate", base + 0x24, "240D00C8", "240D005A"),
        patch("HUD B button blue store", base + 0x30, "A5E307EE", "A5E007EE"),
        patch("HUD A button blue immediate", base + 0x38, "240F0032", "240F00FF"),
        patch("HUD A button red store", base + 0x5C, "A5800AC0", "A58D0AC0"),
    ]


ROM_VERSIONS = {
    "gc-us": dict(
        display_name="GC US",
        build_data_signature=bytes.fromhex(
            "7A656C6461407372643032326A00000030322D31322D31392031333A32383A3039"
        ),
        patches=[
            icon_patch(0x00844750),
            *construct_patches_us(0x00B57944),
            start_patch(0x00AE8BD4),
            *quest_patches(0x00B9DFF0),
            *pause_cursor_patches(
                (0x00BB4448, 0x00BB44A8, 0x00BB44BA),
                ((0x00BAB8C0, 0x00BAB8D4), (0x00BABAAC, 0x00BABAB0)),
            ),
            *textbox_prompt_patches(0x00B87568),
            *message_ocarina_button_a_patches(
                0x00B87840,
                0x00B4BA60, "A426CFFC", "A438CFFC",
                0x00B4BA68, "A438CFFA", "A426CFFA",
            ),
            *shop_cursor_patches(
                0x00E1B468,
                0x00E1B474,
                0x00E1BEF8,
                0x00E1BEFC,
            ),
        ],
    ),
    "gc-us-mq": dict(
        display_name="GC US MQ",
        build_data_signature=bytes.fromhex(
            "7A656C6461407372643032326A00000030322D31322D31392031343A30353A3432"
        ),
        patches=[
            icon_patch(0x00844750),
            *construct_patches_us(0x00B57924),
            start_patch(0x00AE8BD4),
            *quest_patches(0x00B9DFD0),
            *pause_cursor_patches(
                (0x00BB4428, 0x00BB4488, 0x00BB449A),
                ((0x00BAB8A0, 0x00BAB8B4), (0x00BABA8C, 0x00BABA90)),
            ),
            *textbox_prompt_patches(0x00B87548),
            *message_ocarina_button_a_patches(
                0x00B87820,
                0x00B4BA40, "A426CFDC", "A438CFDC",
                0x00B4BA48, "A438CFDA", "A426CFDA",
            ),
            *shop_cursor_patches(
                0x00E1B4E8,
                0x00E1B4F4,
                0x00E1BF78,
                0x00E1BF7C,
            ),
        ],
    ),
    "gc-eu": dict(
        display_name="GC EU",
        build_data_signature=bytes.fromhex(
            "7A656C6461407372643032326A00000030332D30322D32312032303A31323A3233"
        ),
        patches=[
            icon_patch(0x007C9B50),
            *construct_patches_eu(0x00B57144),
            start_patch(0x00AEAB78),
            *quest_patches(0x00B9C490),
            *pause_cursor_patches(
                (0x00BB2AE0, 0x00BB2B54, 0x00BB2B66),
                ((0x00BA9CE0, 0x00BA9CF4), (0x00BA9ECC, 0x00BA9ED0)),
            ),
            *textbox_prompt_patches(0x00B86FB8),
            *message_ocarina_button_a_patches(
                0x00B87298,
                0x00B4DB20, "A426A80C", "A438A80C",
                0x00B4DB28, "A438A80A", "A426A80A",
            ),
            *shop_cursor_patches(
                0x00E196B8,
                0x00E196C4,
                0x00E1A148,
                0x00E1A14C,
            ),
        ],
    ),
    "gc-eu-mq": dict(
        display_name="GC EU MQ",
        build_data_signature=bytes.fromhex(
            "7A656C6461407372643032326A00000030332D30322D32312032303A33373A3139"
        ),
        patches=[
            icon_patch(0x007C9B50),
            *construct_patches_eu(0x00B57124),
            start_patch(0x00AEAB78),
            *quest_patches(0x00B9C470),
            *pause_cursor_patches(
                (0x00BB2AC0, 0x00BB2B34, 0x00BB2B46),
                ((0x00BA9CC0, 0x00BA9CD4), (0x00BA9EAC, 0x00BA9EB0)),
            ),
            *textbox_prompt_patches(0x00B86F98),
            *message_ocarina_button_a_patches(
                0x00B87278,
                0x00B4DB00, "A426A7EC", "A438A7EC",
                0x00B4DB08, "A438A7EA", "A426A7EA",
            ),
            *shop_cursor_patches(
                0x00E19698,
                0x00E196A4,
                0x00E1A128,
                0x00E1A12C,
            ),
        ],
    ),
}


def fail(message):
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)


def format_bytes(data):
    return " ".join(f"{byte:02X}" for byte in data)


def detect_version(rom_data):
    for version, info in ROM_VERSIONS.items():
        if info["build_data_signature"] in rom_data:
            return version, info
    return None, None


def classify_patch(rom_data, patch_info):
    current = rom_data[patch_info.offset:patch_info.offset + len(patch_info.gc)]
    if current == patch_info.gc:
        return "gc"
    if current == patch_info.n64:
        return "n64"
    return "unknown"


def validate_patches(rom_data, patches, reset):
    source_attr = "n64" if reset else "gc"
    target_attr = "gc" if reset else "n64"
    writes = []

    for patch_info in patches:
        source = getattr(patch_info, source_attr)
        target = getattr(patch_info, target_attr)
        current = rom_data[patch_info.offset:patch_info.offset + len(source)]

        if current == target:
            continue

        if current != source:
            fail(
                f"unexpected bytes for {patch_info.name} at 0x{patch_info.offset:X}\n"
                f"  expected: {format_bytes(source)}\n"
                f"  or:       {format_bytes(target)}\n"
                f"  found:    {format_bytes(current)}"
            )

        writes.append((patch_info, target))

    return writes


def print_check(rom_data, patches):
    counts = {"gc": 0, "n64": 0, "unknown": 0}
    for patch_info in patches:
        counts[classify_patch(rom_data, patch_info)] += 1

    print("Patch state:")
    print(f"  GC:      {counts['gc']}")
    print(f"  N64:     {counts['n64']}")
    print(f"  Unknown: {counts['unknown']}")

    if counts["unknown"]:
        print()
        print("Unknown entries:")
        for patch_info in patches:
            if classify_patch(rom_data, patch_info) != "unknown":
                continue
            current = rom_data[patch_info.offset:patch_info.offset + len(patch_info.gc)]
            print(f"  0x{patch_info.offset:X} {patch_info.name}: {format_bytes(current)}")


def apply_writes(rom_path, writes):
    with open(rom_path, "r+b") as f:
        for patch_info, target in writes:
            f.seek(patch_info.offset)
            before = f.read(len(target))
            f.seek(patch_info.offset)
            f.write(target)
            print(
                f"{patch_info.name} 0x{patch_info.offset:X}: "
                f"{format_bytes(before)} -> {format_bytes(target)}"
            )


def build_parser():
    parser = argparse.ArgumentParser(
        description="Change GC OoT button and cursor colors back to N64 colors in decompressed ROMs.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
epilog="""Examples:
  python3 patch_gc_colors.py rom.z64
  python3 patch_gc_colors.py rom.z64 --reset
  python3 patch_gc_colors.py rom.z64 --check
""",
    )
    parser.add_argument("rom_file", help="Path to a decompressed GC OoT ROM")
    parser.add_argument("--reset", action="store_true", help="restore the original GC colors")
    parser.add_argument("--check", action="store_true", help="show patch state without writing")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.reset and args.check:
        parser.error("--reset cannot be combined with --check")

    try:
        with open(args.rom_file, "rb") as f:
            rom_data = f.read()
    except FileNotFoundError:
        fail(f"ROM file '{args.rom_file}' not found")

    version, info = detect_version(rom_data)
    if version is None:
        fail("unknown or unsupported ROM version")

    patches = info["patches"]
    print(f"Detected ROM: {info['display_name']} ({version})")
    print()

    if args.check:
        print_check(rom_data, patches)
        return

    writes = validate_patches(rom_data, patches, args.reset)
    if not writes:
        target = "GC" if args.reset else "N64"
        print(f"Nothing to change; all color patches are already in {target} state.")
        return

    apply_writes(args.rom_file, writes)
    print()
    print("Done!")


if __name__ == "__main__":
    main()
