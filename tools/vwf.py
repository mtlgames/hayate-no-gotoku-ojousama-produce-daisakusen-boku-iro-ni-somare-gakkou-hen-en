"""Variable-width English: proportional Latin glyphs in the three NFTRs and the ADV typewriter hook.

Font: fonts/latin9.txt replaces glyphs 20-7E in LC_H, LC_V and LC_VR (1936-1938) and sets their CWDH
entries to left 1, advance width + 1. NitroSystem text-canvas strings (menus, speaker names, measuring
at 02034528) already advance by CWDH, so they become proportional with no code change.

ADV typewriter (0204F7C4 loop): it draws one character per call and steps the pen itself, by the
full-width advance [obj+0xFAD] for SJIS pairs and (that + 1) / 2 = 5 px for single bytes, at
0204FA3C (rotated canvas) and 0204FAC8 (horizontal). Each site is three instructions
    ldrb r0,[r4,#0xfad] ; add r0,r0,#1 ; add r0,r1,r0,asr #1      (r1 = pen, result stored by caller)
and is replaced by  bl HOOK ; nop ; nop.  HOOK returns r0 = r1 + CWDH advance of the single-byte
character in the draw buffer [r10], looked up with the game's own 02034494 (code -> glyph, FFFF
falls back to the font's default glyph) and 020344DC (glyph -> CWDH entry), font = TextCanvas
02140540's font word. It uses r0-r5 and lr only; r4/r5 are saved. See docs/re/text.md.

Speaker name (0204E750): the game places the name at x = max(0, (100 - 10 * strlen) / 2) + 20, which
is 70 - width for 5 px per byte (the right edge stays at 70 until the name is 50 px wide). NAME
replaces  bl strlen ; mov r1,#10 ; mul r1,r0,r1  at 0204E7FC with  bl NAME ; nop ; nop  and returns
r1 = 2 * the name's CWDH width (02034528 measure, hspace 0, same font as HOOK), so proportional
names keep that rule.

The hooks live in the last 0x100 bytes of the English ARM9 pool (insert.POOL autoload block).
"""
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLYPHS = ROOT / "fonts/latin9.txt"
FONTS = (1936, 1937, 1938)

POOL, POOL_SIZE = 0x0214F420, 0x12000  # insert.POOL / insert.SIZE (checked in insert.menus)
HOOK_REL = POOL_SIZE - 0x100  # code region: HOOK +0, CONTEST +0x50, NAME +0xC4, contest pen word +0xF0
HOOK_ADDR = POOL + HOOK_REL
CONTEST_ADDR = HOOK_ADDR + 0x50
NAME_ADDR = HOOK_ADDR + 0xC4
PEN_ADDR = HOOK_ADDR + 0xF0
HOOK_ASM = """
    push {r4, r5, lr}
    mov r4, r1
    ldr r5, =0x02140544
    ldr r5, [r5]
    mov r0, r5
    ldrb r1, [r10]
    bl 0x02034494
    ldr r1, =0xFFFF
    cmp r0, r1
    ldreq r1, [r5]
    ldrheq r0, [r1, #2]
    mov r1, r0
    mov r0, r5
    bl 0x020344DC
    ldrsb r0, [r0, #2]
    add r0, r4, r0
    pop {r4, r5, pc}
"""
# Contest renderer (020D30A0): it draws each byte pair (or substituted field) through the second
# printf wrapper 02028ECC (TextCanvas 02140520) at y = pair_index * 10 + 5, from 020D389C (row flush)
# and 020D3920 (normal step); r6 holds the pair index of the row (0 = row start). CONTEST replaces
# both BLs: it keeps a pixel pen (reset when r6 == 0), draws at pen + 5, then advances the pen by the
# drawn string's CWDH width (02034528 measure) plus the canvas hspace. The wrapper's one stack
# argument is copied down so it sees the caller's frame layout.
CONTEST_ASM = """
    push {r4, r5, r6, lr}
    sub sp, sp, #8
    ldr r12, [sp, #24]
    str r12, [sp]
    ldr r12, [sp, #28]
    str r12, [sp, #4]
    mov r4, r1
    ldr r5, =PEN
    cmp r6, #0
    moveq r12, #0
    streq r12, [r5]
    ldr r12, [r5]
    add r3, r12, #5
    bl 0x02028ECC
    ldr r6, =0x02140520
    ldr r0, [r6, #4]
    ldr r1, [r6, #8]
    mov r2, r4
    mov r3, #0
    bl 0x02034528
    ldr r1, [r6, #8]
    add r0, r0, r1
    ldr r1, [r5]
    add r1, r1, r0
    str r1, [r5]
    add sp, sp, #8
    pop {r4, r5, r6, pc}
"""
NAME_ASM = """
    push {r4, lr}
    mov r2, r0
    ldr r0, =0x02140544
    ldr r0, [r0]
    mov r1, #0
    mov r3, #0
    bl 0x02034528
    lsl r1, r0, #1
    pop {r4, pc}
"""
NAME_SITE = 0x0204E7FC
NAME_ORIG = bytes.fromhex("e526ffeb" "0a10a0e3" "900101e0")  # bl strlen ; mov r1,#10 ; mul r1,r0,r1
CONTEST_SITES = (0x020D389C, 0x020D3920)
CONTEST_ORIG = {0x020D389C: bytes.fromhex("8a55fdeb"), 0x020D3920: bytes.fromhex("6955fdeb")}
# Assembled with keystone 0.9.2 (HOOK at HOOK_ADDR, CONTEST at CONTEST_ADDR with PEN = PEN_ADDR);
# tests/test_vwf.py reassembles both and compares.
HOOK = bytes.fromhex(
    "30402de90140a0e134509fe5005095e50500a0e10010dae5554cfbeb24109fe5010050e100109505b200d101"
    "0010a0e10500a0e1604cfbebd200d0e1000084e03080bde844051402ffff0000")
CONTEST = bytes.fromhex(
    "70402de908d04de218c09de500c08de51cc09de504c08de50140a0e148509fe5000056e300c0a00300c08505"
    "00c095e505308ce2c81efbeb30609fe5040096e5081096e50420a0e10030a0e3594cfbeb081096e5010080e0"
    "001095e5001081e0001085e508d08de27080bde81014160220051402")
NAME = bytes.fromhex(
    "10402de90020a0e114009fe5000090e50010a0e30030a0e3494cfbeb8010a0e11080bde844051402")


def region():
    """The 0x100 bytes written at HOOK_REL in the English pool."""
    out = bytearray(0x100)
    out[:len(HOOK)] = HOOK
    out[0x50:0x50 + len(CONTEST)] = CONTEST
    out[0xC4:0xC4 + len(NAME)] = NAME
    assert len(HOOK) <= 0x50 and 0x50 + len(CONTEST) <= 0xC4 and 0xC4 + len(NAME) <= 0xF0
    return bytes(out)
SITE_ORIG = bytes.fromhex("ad0fd4e5" "010080e2" "c00081e0")
SITE_ORIG_H = bytes.fromhex("ac0fd4e5" "010080e2" "c00081e0")
SITES = {0x0204FA3C: SITE_ORIG, 0x0204FAC8: SITE_ORIG_H}
NOP = bytes.fromhex("0000a0e1")  # mov r0, r0


def bl(src, dest):
    return struct.pack("<I", 0xEB000000 | ((dest - src - 8) >> 2) & 0xFFFFFF)


def site_patch(site):
    return bl(site, HOOK_ADDR) + NOP + NOP


def head_patches():
    """[(ram address, original bytes, new bytes, label)] for the ARM9 head."""
    out = [(s, want, site_patch(s), f"arm9:vwf:{s:08X}") for s, want in SITES.items()]
    out += [(s, CONTEST_ORIG[s], bl(s, CONTEST_ADDR), f"arm9:vwf:contest:{s:08X}") for s in CONTEST_SITES]
    out.append((NAME_SITE, NAME_ORIG, bl(NAME_SITE, NAME_ADDR) + NOP + NOP, f"arm9:vwf:name:{NAME_SITE:08X}"))
    return out


def load(path=GLYPHS):
    """{code: rows}: 9 rows of '#'/'.', all the glyph's width."""
    glyphs = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        code, art = line.split()
        rows = art.split("/")
        assert len(rows) == 9 and len({len(r) for r in rows}) == 1, code
        glyphs[int(code, 16)] = rows
    assert sorted(glyphs) == list(range(0x20, 0x7F)), "fonts/latin9.txt needs all of 20-7E"
    return glyphs


def advance(rows):
    return len(rows[0]) + 1


def advances():
    """{char: px} for printable ASCII."""
    return {chr(c): advance(r) for c, r in load().items()}


def _grid(rows):
    return [[1 if x < len(r) and r[x] == "#" else 0 for x in range(9)] for r in rows]


def _rotate(g, flags):
    if not flags & 2:
        return g
    if flags & 4:  # LC_VR: stored[r][p] = upright[p][8-r]
        return [[g[p][8 - r] for p in range(9)] for r in range(9)]
    return [[g[8 - p][r] for p in range(9)] for r in range(9)]  # LC_V: 90 degrees clockwise


def _pack(g):
    v = 0
    for row in g:
        for b in row:
            v = v << 1 | b
    return (v << 7).to_bytes(11, "big")


def font_writes(font, mapping, glyphs=None):
    """[(offset, bytes, label)] for one NFTR: glyph bitmaps and CWDH entries of 20-7E."""
    glyphs = glyphs or load()
    cglp, cwdh = struct.unpack_from("<II", font, 0x20)
    assert struct.unpack_from("<BBH", font, cglp) == (9, 9, 11)
    flags = font[cglp + 7]
    first = struct.unpack_from("<H", font, cwdh)[0]
    out = []
    for code, rows in sorted(glyphs.items()):
        g = mapping[code]
        out.append((cglp + 8 + g * 11, _pack(_rotate(_grid(rows), flags)), f"glyph:{code:02X}"))
        if flags & 4:
            stored = 9  # retail LC_VR stores 9 for every glyph
        elif flags & 2:
            # LC_V: the width byte clips the rotated bitmap's columns, i.e. the glyph's height counted
            # up from its bottom row (retail '.' 2, 'm' 7, 'A' 9).
            stored = max(1, 9 - next((y for y in range(9) if "#" in rows[y]), 8))
        else:
            stored = len(rows[0])
        out.append((cwdh + 8 + 3 * (g - first), bytes((1, stored, advance(rows))), f"cwdh:{code:02X}"))
    return out
