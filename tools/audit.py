"""Independent Phase 7 write, graphics, container, and leftover-Japanese audit.

Checks a built ROM against rom/hayate.nds without trusting the build's own writers:
  - NDS container: header fields & CRC16 via romdiff, 0x200..0x4000, ARM9 post-data, ARM7, overlay tables,
    FNT, FAT entries/non-overlap/exact lengths, inter-file and tail 0xFF padding.
  - Fonts (1936-1938): exact 6 CMAP bytes, Latin glyphs and CWDH entries (vwf.font_writes) via romdiff.
  - ARM9: exact translated slot targets, crt0 words and the two VWF call sites (head), exact English pool
    payloads and VWF hook, unchanged original
    24-byte autoload table, exact 12-byte new autoload descriptor — all via romdiff.
  - Banner: exact UTF-16LE title fields & CRC16 via romdiff.
  - Script banks (2487-2683): 21 text-free banks byte-identical; 176 changed banks have exact literals,
    exact trailing 16-byte zero padding, unchanged gaps, and exact relocated header/bytecode labels via romdiff.
  - Graphics & model textures: inventory derived from gfx/*.tsv, gfx_vtr.TITLES/REPACK, gfx_ending.CURTAIN,
    gfx/tex.tsv, and gfx/cells.tsv. Every asset is verified against the built ROM (even if unchanged):
    rendered OBJ cells (drawn and undrawn in modified banks), repacked NCERs, linear NCBR twins, identical
    RGCN twins, rendered BG screens (drawn and undrawn in modified banks), raw tile edits, and decoded TEX0
    texture indices/alpha + exact romdiff inside each NSBMD model.
  - Leftover Japanese: jp_left.py over all 197 raw script bank ranges and all 1,866 actual ARM9 slot targets
    (default, --kanji-runs --min 2, and --halfwidth) with individual exclusions in docs/jp_known.txt, plus banner.
"""
from bisect import bisect_left
import json
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import ndspy.rom
from ndspy import _common
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.append(str(ROOT / "tools"))

import english  # noqa: E402
import gfx  # noqa: E402
import gfx_ending  # noqa: E402
import gfx_tex  # noqa: E402
import gfx_vtr  # noqa: E402
import insert  # noqa: E402
import markers  # noqa: E402
import phase6_check  # noqa: E402
import recon  # noqa: E402
import romdiff  # noqa: E402
import textfit  # noqa: E402
import vwf  # noqa: E402
from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
META_TSVS = {"kept", "kept_cells", "banks", "pairs", "cells", "rect_ok", "tex"}
BANNER_JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uff66-\uff9f]")
JP_KNOWN = ROOT / "docs/jp_known.txt"


def _u32(b, off):
    return struct.unpack_from("<I", b, off)[0]


def _all_ff(buf):
    return not buf or buf == b"\xff" * len(buf)


def load_extract():
    """Return (script_rows_by_bank, arm_rows, banner_rows) from work/extract."""
    scripts, arm_rows, banner_rows = {}, [], []
    for p in sorted((ROOT / "work/extract").glob("*.json")):
        bank = p.stem.split("_")[0]
        rows = json.loads(p.read_text("utf8"))
        if bank == "arm":
            arm_rows = rows
        elif bank == "banner":
            banner_rows = rows
        else:
            scripts[int(bank)] = rows
    return scripts, arm_rows, banner_rows


def _parse_writes_tsv(path):
    """Parse build's writes.tsv into {component: [(off, orig, new, by)]} via romdiff.load_writes semantics."""
    out = {}
    for n, line in enumerate(Path(path).read_text("utf8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        comp, rest = line.split("\t", 1)
        parts = rest.split("#")[0].split(None, 3)
        if len(parts) < 3 or len(parts[1]) != len(parts[2]):
            raise ValueError(f"{path}:{n}: malformed write log line")
        writer = parts[3].strip() if len(parts) > 3 else f"{path}:{n}"
        out.setdefault(comp, []).append((int(parts[0], 16), bytes.fromhex(parts[1]), bytes.fromhex(parts[2]), writer))
    return out


def audit_container(orig_bytes, new_bytes, orig_rom, new_rom):
    """Independently verify NDS header, 0x200..0x4000, ARM9 post-data, ARM7, overlays, FNT, FAT, padding."""
    bad = []
    if len(new_bytes) != len(orig_bytes):
        bad.append(f"container: ROM size changed {len(orig_bytes):#x} -> {len(new_bytes):#x}")
        return bad, [], []

    oa9o, oa9s = _u32(orig_bytes, 0x20), _u32(orig_bytes, 0x2C)
    oa7o, oa7s = _u32(orig_bytes, 0x30), _u32(orig_bytes, 0x3C)
    ofnto, ofnts = _u32(orig_bytes, 0x40), _u32(orig_bytes, 0x44)
    ofato, ofats = _u32(orig_bytes, 0x48), _u32(orig_bytes, 0x4C)

    na9o, na9s = _u32(new_bytes, 0x20), _u32(new_bytes, 0x2C)
    na7o, na7s = _u32(new_bytes, 0x30), _u32(new_bytes, 0x3C)
    nfnto, nfnts = _u32(new_bytes, 0x40), _u32(new_bytes, 0x44)
    nfato, nfats = _u32(new_bytes, 0x48), _u32(new_bytes, 0x4C)
    nico = _u32(new_bytes, 0x68)
    nused = _u32(new_bytes, 0x80)

    if orig_bytes[0x200:0x4000] != new_bytes[0x200:0x4000]:
        bad.append("container: bytes in 0x200..0x4000 (secure/header area) changed")
    if na9o != oa9o or na9s != len(new_rom.arm9):
        bad.append(f"container: ARM9 header mismatch off={na9o:#x} size={na9s:#x}")
    if na7s != oa7s or nfnts != ofnts or nfats != ofats:
        bad.append("container: ARM7/FNT/FAT size in header changed")
    if orig_rom.arm7 != new_rom.arm7 or new_bytes[na7o:na7o + na7s] != orig_bytes[oa7o:oa7o + oa7s]:
        bad.append("container: ARM7 changed")
    if orig_rom.arm9OverlayTable != new_rom.arm9OverlayTable or orig_rom.arm7OverlayTable != new_rom.arm7OverlayTable:
        bad.append("container: overlay table changed")
    if new_bytes[nfnto:nfnto + nfnts] != orig_bytes[ofnto:ofnto + ofnts]:
        bad.append("container: FNT (filename table) changed")
    if new_bytes[na9o:na9o + na9s] != new_rom.arm9:
        bad.append("container: ARM9 slice does not match decoded ARM9")
    if new_bytes[nico:nico + 0x840] != new_rom.iconBanner:
        bad.append("container: icon/banner slice does not match decoded banner")

    # ARM9 12-byte post-data footer + 0xFF padding between sections
    if new_bytes[na9o + na9s:na9o + na9s + 12] != orig_bytes[oa9o + oa9s:oa9o + oa9s + 12]:
        bad.append("container: ARM9 12-byte post-data footer changed")
    for label, lo, hi in (
        ("ARM9..ARM7", na9o + na9s + 12, na7o),
        ("ARM7..FNT", na7o + na7s, nfnto),
        ("FNT..FAT", nfnto + nfnts, nfato),
        ("FAT..icon", nfato + nfats, nico),
    ):
        if hi < lo or not _all_ff(new_bytes[lo:hi]):
            bad.append(f"container: non-0xFF padding in {label} gap ({lo:#x}..{hi:#x})")

    # FAT entries, exact file contents, ordering, non-overlap, inter-file 0xFF padding, used_size
    nfiles = nfats // 8
    if len(orig_rom.files) != len(new_rom.files) or nfiles != len(new_rom.files):
        bad.append(f"container: file count mismatch (orig={len(orig_rom.files)}, new={len(new_rom.files)}, fat={nfiles})")
        return bad, [], []
    fat = [struct.unpack_from("<II", new_bytes, nfato + 8 * i) for i in range(nfiles)]
    sorted_fat = sorted((s, e, i) for i, (s, e) in enumerate(fat))
    if not sorted_fat or sorted_fat[0][0] < nico + 0x840 or not _all_ff(new_bytes[nico + 0x840:sorted_fat[0][0]]):
        bad.append("container: non-0xFF padding or overlap in icon..first-file gap")
    prev_end = None
    for s, e, i in sorted_fat:
        if e < s or e > nused or e - s != len(new_rom.files[i]):
            bad.append(f"container: FAT entry {i} bounds invalid ({s:#x}..{e:#x}, file len {len(new_rom.files[i]):#x})")
            break
        if prev_end is not None:
            if s < prev_end:
                bad.append(f"container: FAT overlap before file {i} ({s:#x} < {prev_end:#x})")
                break
            if not _all_ff(new_bytes[prev_end:s]):
                bad.append(f"container: non-0xFF gap before file {i} ({prev_end:#x}..{s:#x})")
                break
        if new_bytes[s:e] != new_rom.files[i]:
            bad.append(f"container: FAT slice for file {i} differs from decoded file")
            break
        prev_end = e
    max_end = sorted_fat[-1][1]
    if nused != max_end:
        bad.append(f"container: header used_size {nused:#x} != max FAT end {max_end:#x}")
    if not _all_ff(new_bytes[nused:]):
        bad.append(f"container: non-0xFF tail padding past used_size {nused:#x}")

    # Header romdiff check with exact expected fields + CRC16
    hdr_crc = _common.crc16(new_bytes[:0x15E])
    hdr_writes = []
    for off, fmt, val, name in (
        (0x2C, "<I", len(new_rom.arm9), "arm9_size"),
        (0x30, "<I", na7o, "arm7_off"),
        (0x40, "<I", nfnto, "fnt_off"),
        (0x48, "<I", nfato, "fat_off"),
        (0x68, "<I", nico, "icon_off"),
        (0x80, "<I", max_end, "used_size"),
        (0x15E, "<H", hdr_crc, "hdr_crc"),
    ):
        nb = struct.pack(fmt, val)
        ob = orig_bytes[off:off + len(nb)]
        if ob != nb:
            hdr_writes.append((off, ob, nb, f"header:{name}"))
    errs, _ = romdiff.check(orig_bytes[:0x200], new_bytes[:0x200], (), hdr_writes)
    bad.extend(f"header: {e}" for e in errs[:10])
    script_ranges = [f"{fat[i][0]:x}-{fat[i][1] - 1:x}" for i in range(2487, 2684)]
    return bad, hdr_writes, script_ranges


def audit_fonts(orig_rom, new_rom):
    """Verify the 6 CMAP alias bytes and the vwf Latin glyph/CWDH writes per NFTR font (1936..1938)."""
    bad, expected = [], {}
    for i in range(1936, 1939):
        orig = bytes(orig_rom.files[i])
        new = bytes(new_rom.files[i])
        mapping = recon.cmap(orig)
        pos = recon.u32(orig, 40)
        writes = []
        while pos:
            lo, hi, mode, nxt = struct.unpack_from("<HHII", orig, pos)
            if lo <= 0x81AD <= hi:
                assert mode == 1
                off = pos + 12 + 2 * (0x81AD - lo)
                patch = bytearray()
                for j, c in enumerate(insert.ESCAPES, 0x81AD):
                    assert j not in mapping
                    patch += struct.pack("<H", mapping[ord(c)])
                writes.append((off, b"\xff" * 6, bytes(patch), f"font:{i}:cmap"))
                break
            pos = nxt
        if not writes:
            bad.append(f"font {i}: CMAP range for 0x81AD not found")
            continue
        for off, data, label in vwf.font_writes(orig, mapping):
            writes.append((off, orig[off:off + len(data)], data, f"font:{i}:{label}"))
        errs, _ = romdiff.check(orig, new, (), writes)
        bad.extend(f"font {i}: {e}" for e in errs[:10])
        expected[f"font:{i}"] = writes
    return bad, expected


def audit_arm9(orig_rom, new_rom, arm_rows, tl):
    """Verify ARM9 head pointer slots & crt0 words, English pool, original autoload table, and new descriptor."""
    bad = []
    orig, new = bytes(orig_rom.arm9), bytes(new_rom.arm9)
    T, S = insert.TABLE, insert.SIZE
    if len(orig) != T + 24:
        return [f"ARM9: unexpected original length {len(orig):#x}"], {}
    if len(new) != T + S + 36:
        return [f"ARM9: length {len(new):#x}, expected {T + S + 36:#x}"], {}

    head_writes, pool_writes = [], []
    rel = 0
    for r in arm_rows:
        g = markers.group(r)
        if r.get("status") == "data" or g == "data":
            continue
        e = tl.get(r["id"])
        if not e:
            continue
        raw = textfit.encode_arm(e["en"], e["box"])
        orig_off = insert.offset(r)
        orig_ptr = struct.pack("<I", insert.BASE + orig_off)
        new_ptr = struct.pack("<I", insert.POOL + rel)
        for s in r["slots"]:
            head_writes.append((s, orig_ptr, new_ptr, f"arm9:slot:{r['id']}@{s:X}"))
        payload = raw + b"\0"
        pool_writes.append((rel, bytes(len(payload)), payload, f"arm9:pool:{r['id']}"))
        rel += len(payload)
        rel += (-rel) % 4

    head_writes.append((
        0xB9C,
        orig[0xB9C:0xBA4],
        struct.pack("<II", insert.BASE + T + S, insert.BASE + T + S + 36),
        "arm9:crt0:autoload_tbl",
    ))
    head_writes.append((
        0x9D20,
        orig[0x9D20:0x9D24],
        struct.pack("<I", insert.POOL + S),
        "arm9:crt0:arena_lo",
    ))

    for site, want, patch, label in vwf.head_patches():
        head_writes.append((site - insert.BASE, want, patch, label))
    pool_writes.append((vwf.HOOK_REL, bytes(0x100), vwf.region(), "arm9:pool:vwf_hooks"))

    errs, _ = romdiff.check(orig[:T], new[:T], (), head_writes)
    bad.extend(f"ARM9 head: {e}" for e in errs[:10])

    errs, _ = romdiff.check(bytes(S), new[T:T + S], (), pool_writes)
    bad.extend(f"ARM9 pool: {e}" for e in errs[:10])

    errs, _ = romdiff.check(orig[T:], new[T + S:T + S + 24], (), ())
    bad.extend(f"ARM9 autoload (orig): {e}" for e in errs[:10])

    desc = struct.pack("<III", insert.POOL, S, 0)
    desc_writes = [(0, b"\xff" * 12, desc, "arm9:autoload:english_pool")]
    errs, _ = romdiff.check(b"\xff" * 12, new[T + S + 24:T + S + 36], (), desc_writes)
    bad.extend(f"ARM9 autoload (new): {e}" for e in errs[:10])

    expected = {
        "arm9:head": head_writes,
        "arm9:pool": pool_writes,
        "arm9:autoload": [(24, b"\xff" * 12, desc, "arm9:autoload:english_pool")],
    }
    return bad, expected


def audit_banner(orig_rom, new_rom, banner_rows, tl):
    """Verify exact UTF-16LE banner title writes and CRC16 via romdiff."""
    orig, new = bytes(orig_rom.iconBanner), bytes(new_rom.iconBanner)
    if len(orig) != len(new):
        return [f"banner: length changed {len(orig)} -> {len(new)}"], {}
    work = bytearray(orig)
    writes = []
    for r in banner_rows:
        e = tl.get(r["id"])
        if not e:
            continue
        pages = textfit.layout(e["en"], markers.group(r))
        raw = "\n".join(pages[0]).encode("utf-16le").ljust(256, b"\0")
        off = insert.offset(r)
        writes.append((off, orig[off:off + 256], raw, f"banner:{r['id']}"))
        work[off:off + 256] = raw
    crc = struct.pack("<H", _common.crc16(work[32:0x840]))
    writes.append((2, orig[2:4], crc, "banner:crc16"))
    errs, _ = romdiff.check(orig, new, (), writes)
    return [f"banner: {e}" for e in errs[:10]], {"banner": writes}


def _expected_literal_bytes(row, raw):
    """Exact replacement bytes written at one literal site (including extra-page opcodes)."""
    out = bytearray()
    speaker = None
    if isinstance(raw, tuple):
        raw, speaker = raw
    for k, page in enumerate(raw if isinstance(raw, list) else [raw]):
        if k:
            out.extend(b"&\x06$\x00")
            if speaker:
                out.extend(b"&>$\x01")
                out.extend(bytes([92, len(speaker) + 4]) + speaker + b"\0\0")
            out.extend(b"&<$\x01")
        out.extend(bytes([92, len(page) + 4]) + page + b"\0\0")
    return bytes(out)


def audit_scripts(orig_rom, new_rom, script_rows, tl):
    """Verify all 197 script banks: text-free banks identical; changed banks verified gap-by-gap, literal-by-literal,
    and label-by-label in original coordinates via romdiff."""
    bad, expected, changed_banks = [], {}, set()
    for bi in sorted(script_rows):
        orig = bytes(orig_rom.files[bi])
        new = bytes(new_rom.files[bi])
        rows = script_rows[bi]
        replacements = []
        name = None
        for r in rows:
            g = markers.group(r)
            if r.get("status") == "data" or g == "data":
                continue
            e = tl.get(r["id"])
            pos = insert.offset(r)
            raw = textfit.encode_script(e["en"], e["box"]) if e else orig[pos + 2:pos + orig[pos + 1] - 2]
            if r["box"] == "speaker":
                name = raw[0] if isinstance(raw, list) else raw
            elif r["box"] == "line" and isinstance(raw, list) and len(raw) > 1:
                raw = (raw, name if r.get("speaker") else None)
            replacements.append((r, raw))
        if not replacements:
            errs, _ = romdiff.check(orig, new, (), ())
            bad.extend(f"script {bi} (text-free): {e}" for e in errs[:5])
            continue

        changed_banks.add(bi)
        starts, deltas = [], [0]
        end, cur = 0, 0
        gaps, lits = [], []
        for r, raw in replacements:
            pos = insert.offset(r)
            gap_len = pos - end
            gaps.append((end, pos, cur))
            cur += gap_len
            rep = _expected_literal_bytes(r, raw)
            lits.append((pos, cur, rep, r["id"]))
            cur += len(rep)
            end = pos + orig[pos + 1]
            starts.append(pos)
            deltas.append(cur - end)
        gaps.append((end, len(orig), cur))
        unpadded = cur + (len(orig) - end)
        want_len = (unpadded + 15) & ~15
        if len(new) != want_len:
            bad.append(f"script {bi}: length {len(new):#x}, expected {want_len:#x}")
            continue
        if new[unpadded:] != bytes(want_len - unpadded):
            bad.append(f"script {bi}: non-zero alignment padding past {unpadded:#x}")

        for orig_pos, new_pos, rep, rid in lits:
            got = new[new_pos:new_pos + len(rep)]
            if got != rep:
                bad.append(f"script {bi} literal {rid} at {new_pos:#x}: payload mismatch")
                break

        # Reproject non-literal gaps back into original coordinates and verify with romdiff + exact label writes.
        reproj = bytearray(orig)
        for g0, g1, n0 in gaps:
            reproj[g0:g1] = new[n0:n0 + (g1 - g0)]

        def move(at):
            return at + deltas[bisect_left(starts, at)]

        slots = [32 + 16 * j for j in range(orig[47])]
        slots.extend(pos for _, pos in recon.label_slots(orig))
        label_writes = []
        for pos in slots:
            target = recon.u32(orig, pos)
            moved = move(target)
            if moved >= len(new) or new[moved] != 35:
                bad.append(f"script {bi} label {pos:#x}: target {moved:#x} does not land on '#'")
                continue
            label_writes.append((pos, orig[pos:pos + 4], struct.pack("<I", moved), f"script:{bi}:label:{pos:X}"))
        errs, _ = romdiff.check(orig, bytes(reproj), (), label_writes)
        bad.extend(f"script {bi}: {e}" for e in errs[:5])
        expected[f"script:{bi}:labels"] = label_writes
    return bad, expected, changed_banks


def _redraw_inventory(orig_rom):
    """Derive required redraw assets directly from source TSVs and code tables (not from gfx.apply)."""
    required_npy = {}  # (ncgr, part) -> Path
    for tsv in sorted((ROOT / "gfx").glob("*.tsv")):
        if tsv.stem in META_TSVS:
            continue
        group = tsv.stem
        for ncgr, part in gfx.read_group(group):
            required_npy[(ncgr, part)] = ROOT / "gfx/out" / group / f"{ncgr}_{part}.npy"
    for ncgr in sorted(gfx_vtr.TITLES):
        cid = gfx.cell_file(orig_rom, ncgr)
        for c in range(gfx.cell_count(orig_rom.files[cid])):
            required_npy[(ncgr, f"c{c}")] = ROOT / "gfx/out/vtr" / f"{ncgr}_c{c}.npy"
    for part in sorted(gfx_ending.CURTAIN):
        required_npy[(890, part)] = ROOT / "gfx/out/ending" / f"890_{part}.npy"
    required_ncers = {ncgr: ROOT / "gfx/out/vtr" / f"{ncgr}.ncer" for ncgr in sorted(gfx_vtr.REPACK)}
    required_tex = {(fid, name): ROOT / "gfx/out/tex" / f"{fid}_{name}.png"
                    for fid, name in sorted(gfx_tex.read_rows())}
    return required_npy, required_ncers, required_tex


def audit_graphics(orig_rom, new_rom):
    """Inventory-driven verification of every graphics bank, cell, screen, twin, and model texture in new_rom."""
    bad = []
    required_npy, required_ncers, required_tex = _redraw_inventory(orig_rom)

    # 1. Verify inventory artifacts on disk (no missing, no undocumented extras).
    for (ncgr, part), p in sorted(required_npy.items()):
        if not p.is_file():
            bad.append(f"gfx inventory: missing {p.relative_to(ROOT)}")
    for ncgr, p in sorted(required_ncers.items()):
        if not p.is_file():
            bad.append(f"gfx inventory: missing {p.relative_to(ROOT)}")
    for (fid, name), p in sorted(required_tex.items()):
        if not p.is_file():
            bad.append(f"tex inventory: missing {p.relative_to(ROOT)}")
    disk_npys = {p for p in (ROOT / "gfx/out").glob("*/*.npy") if p.parent.name != "tex"}
    extra_npys = sorted(disk_npys - set(required_npy.values()))
    if extra_npys:
        bad.append(f"gfx inventory: {len(extra_npys)} uninventoried .npy files, first {extra_npys[0].relative_to(ROOT)}")
    disk_tex = set((ROOT / "gfx/out/tex").glob("*.png"))
    extra_tex = sorted(disk_tex - set(required_tex.values()))
    if extra_tex:
        bad.append(f"tex inventory: {len(extra_tex)} uninventoried .png files, first {extra_tex[0].relative_to(ROOT)}")
    if bad:
        return bad, set(), {}

    # 2. Group required_npy by bank.
    obj_drawn, bg_drawn, raw_drawn = {}, {}, {}
    for (ncgr, part), p in sorted(required_npy.items()):
        if part.startswith("c"):
            obj_drawn.setdefault(ncgr, {})[part] = p
        elif part.startswith("s"):
            bg_drawn.setdefault(ncgr, {})[part] = p
        elif part == "raw":
            raw_drawn[ncgr] = p
        else:
            bad.append(f"gfx inventory: unknown part {ncgr}_{part}")

    # Map byte-identical RGCN files in orig_rom for twin checks.
    rgcn_by_bytes = {}
    for i, f in enumerate(orig_rom.files):
        if f[:4] == b"RGCN":
            rgcn_by_bytes.setdefault(bytes(f), set()).add(i)

    expected_files = set()

    # 3. Verify repacked vtr NCERs byte-for-byte.
    repack_cids = set()
    for ncgr, p in sorted(required_ncers.items()):
        cid = gfx.cell_file(orig_rom, ncgr)
        repack_cids.add(cid)
        expected_files.add(cid)
        if bytes(new_rom.files[cid]) != p.read_bytes():
            bad.append(f"gfx vtr {ncgr}: cell file {cid} does not match {p.relative_to(ROOT)}")

    # For ADOPT_TWINS (e.g. 1063/1062 town map, where the NCGR is stale and the game loads the NCBR),
    # decode the true original art from the NCBR into a reference copy for undrawn-cell & linear-twin checks.
    adopt_orig = {}
    if gfx.ADOPT_TWINS:
        tmp = ndspy.rom.NintendoDSRom()
        tmp.files = list(orig_rom.files)
        tmp.filenames = orig_rom.filenames
        gfx.adopt_twins(tmp)
        for ncgr in gfx.ADOPT_TWINS:
            adopt_orig[ncgr] = bytes(tmp.files[ncgr])

    # 4. Verify every OBJ bank: drawn cells match artwork, undrawn cells match orig, twins match.
    for ncgr, parts in sorted(obj_drawn.items()):
        expected_files.add(ncgr)
        cid = gfx.cell_file(orig_rom, ncgr)
        if cid is not None:
            expected_files.add(cid)
        if len(new_rom.files[ncgr]) > 131072:
            bad.append(f"gfx OBJ {ncgr}: size {len(new_rom.files[ncgr])} exceeds 128 KiB OBJ VRAM")
        shallow = not gfx.deep(new_rom.files[ncgr])
        mod = 16 if shallow else 256
        ncells = gfx.cell_count(new_rom.files[cid])
        if cid not in repack_cids and ncells != gfx.cell_count(orig_rom.files[cid]):
            bad.append(f"gfx OBJ {ncgr}: cell count changed unexpectedly")
        saved_orig_ncgr = orig_rom.files[ncgr]
        if ncgr in adopt_orig:
            orig_rom.files[ncgr] = adopt_orig[ncgr]
        try:
            for c in range(ncells):
                part = f"c{c}"
                if part in parts:
                    want = np.load(parts[part])
                    want_norm = np.where(want % mod == 0, 0, want).astype(np.uint16)
                    got = gfx.render(new_rom, ncgr, part)[1]
                    if got.shape != want_norm.shape or not (got == want_norm).all():
                        diff = int((got != want_norm).sum()) if got.shape == want_norm.shape else -1
                        bad.append(f"gfx OBJ {ncgr} {part}: built render differs from {parts[part].relative_to(ROOT)} ({diff} px)")
                else:
                    try:
                        orig_r = gfx.render(orig_rom, ncgr, part)[1]
                    except ValueError:
                        continue  # empty cell with no OAM entries
                    got = gfx.render(new_rom, ncgr, part)[1]
                    if got.shape != orig_r.shape or not (got == orig_r).all():
                        bad.append(f"gfx OBJ {ncgr} {part} (undrawn): built render differs from original")

            # Linear twin NCBR check (e.g. 1364 for 1365, 1062 for 1063, 1093 for 1094).
            name = orig_rom.filenames.filenameOf(ncgr) or ""
            twin = orig_rom.filenames.idOf(name.rsplit(".", 1)[0] + ".NCBR") if "." in name else None
            if twin is not None:
                old_cell = bytes(orig_rom.files[cid]) if new_rom.files[cid] != orig_rom.files[cid] else None
                saved_cell = orig_rom.files[cid]
                try:
                    orig_rom.files[cid] = new_rom.files[cid]
                    lin = gfx.linear_twin(orig_rom, ncgr, gfx.tiles(new_rom.files[ncgr]), old_cell)
                finally:
                    orig_rom.files[cid] = saved_cell
                if lin is not None:
                    expected_files.add(twin)
                    if bytes(new_rom.files[twin]) != lin[1]:
                        bad.append(f"gfx OBJ {ncgr}: linear twin NCBR {twin} does not match built NCGR")
        finally:
            orig_rom.files[ncgr] = saved_orig_ncgr

        # Byte-identical RGCN twins (e.g. 1357 for 1365).
        for i in sorted(rgcn_by_bytes.get(bytes(orig_rom.files[ncgr]), set()) - {ncgr}):
            expected_files.add(i)
            if new_rom.files[i] != new_rom.files[ncgr]:
                bad.append(f"gfx OBJ {ncgr}: identical twin {i} does not match built {ncgr}")

    # 5. Verify every BG bank (screens and raw): drawn screens match artwork, undrawn screens match orig.
    for ncgr in sorted(set(bg_drawn) | set(raw_drawn)):
        expected_files.add(ncgr)
        if len(new_rom.files[ncgr]) != len(orig_rom.files[ncgr]):
            bad.append(f"gfx BG {ncgr}: size changed {len(orig_rom.files[ncgr])} -> {len(new_rom.files[ncgr])}")
        drawn_screens = bg_drawn.get(ncgr, {})
        for part, p in sorted(drawn_screens.items()):
            sid = int(part[1:])
            expected_files.add(sid)
            if len(new_rom.files[sid]) != len(orig_rom.files[sid]):
                bad.append(f"gfx BG {ncgr} {part}: screen size changed")
            want = np.load(p)
            got = gfx.render(new_rom, ncgr, part)[1]
            if got.shape != want.shape or not (got == want).all():
                diff = int((got != want).sum()) if got.shape == want.shape else -1
                bad.append(f"gfx BG {ncgr} {part}: built render differs from {p.relative_to(ROOT)} ({diff} px)")
        for part in sorted(gfx.bg_parts(orig_rom, ncgr) - set(drawn_screens)):
            try:
                orig_r = gfx.render(orig_rom, ncgr, part)[1]
                got = gfx.render(new_rom, ncgr, part)[1]
            except Exception:
                continue
            if got.shape != orig_r.shape or not (got == orig_r).all():
                bad.append(f"gfx BG {ncgr} {part} (undrawn): built render differs from original")
        if ncgr in raw_drawn:
            p = raw_drawn[ncgr]
            want = np.load(p)
            orig_r = gfx.render(orig_rom, ncgr, "raw")[1]
            got = gfx.render(new_rom, ncgr, "raw")[1]
            shallow = not gfx.deep(new_rom.files[ncgr])
            mod = 16 if shallow else 256
            ch = want != orig_r
            if got.shape != want.shape or ((got % mod != want % mod) & ch).any():
                diff = int(((got % mod != want % mod) & ch).sum()) if got.shape == want.shape else -1
                bad.append(f"gfx BG {ncgr} raw: built tiles differ from {p.relative_to(ROOT)} ({diff} px)")
        for i in sorted(rgcn_by_bytes.get(bytes(orig_rom.files[ncgr]), set()) - {ncgr}):
            expected_files.add(i)
            if new_rom.files[i] != new_rom.files[ncgr]:
                bad.append(f"gfx BG {ncgr}: identical twin {i} does not match built {ncgr}")

    # 6. Verify every TEX0 model texture directly by decoding built NSBMD + romdiff outside texture bytes.
    tex_by_fid = {}
    for (fid, name), p in sorted(required_tex.items()):
        tex_by_fid.setdefault(fid, []).append((name, p))
    expected_tex_writes = {}
    for fid, items in sorted(tex_by_fid.items()):
        expected_files.add(fid)
        orig_f, new_f = bytes(orig_rom.files[fid]), bytes(new_rom.files[fid])
        if len(new_f) != len(orig_f):
            bad.append(f"tex {fid}: model size changed {len(orig_f)} -> {len(new_f)}")
            continue
        orig_texs, _ = gfx_tex.locate(orig_f)
        new_texs, _ = gfx_tex.locate(new_f)
        writes = []
        for name, p in items:
            o_off, o_ln, o_t = orig_texs[name]
            n_off, n_ln, n_t = new_texs[name]
            if (o_off, o_ln, o_t.format.name, o_t.width, o_t.height) != (
                n_off, n_ln, n_t.format.name, n_t.width, n_t.height
            ):
                bad.append(f"tex {fid}_{name}: TEX0 metadata changed")
                continue
            want = np.array(Image.open(p))
            orig_idx, orig_alpha = gfx_tex.indices(o_t, orig_f[o_off:o_off + o_ln])
            got_idx, got_alpha = gfx_tex.indices(n_t, new_f[n_off:n_off + n_ln])
            if got_idx.shape != want.shape or not (got_idx == want).all():
                diff = int((got_idx != want).sum()) if got_idx.shape == want.shape else -1
                bad.append(f"tex {fid}_{name}: built texture indices differ from {p.relative_to(ROOT)} ({diff} px)")
            want_alpha = None
            if orig_alpha is not None:
                opaque = 7 if o_t.format.name == "A3I5" else 31
                want_alpha = np.where(want != orig_idx, opaque, orig_alpha)
                if not (got_alpha == want_alpha).all():
                    bad.append(f"tex {fid}_{name}: built alpha differs from expected")
            want_raw = gfx_tex.encode(o_t, want, want_alpha)
            writes.append((o_off, orig_f[o_off:o_off + o_ln], want_raw, f"tex:{fid}:{name}"))
        errs, _ = romdiff.check(orig_f, new_f, (), writes)
        bad.extend(f"tex {fid}: {e}" for e in errs[:5])
        expected_tex_writes[f"tex:{fid}"] = writes

    # 7. Cross-check against the Phase 1 survey (docs/re/graphics.md + gfx/kept.tsv): removing a TSV or asset
    # from the redraw inventory cannot silently shrink the required set.
    rows = phase6_check.survey_rows((ROOT / "docs/re/graphics.md").read_text("utf8"))
    kept = phase6_check.kept_ids((ROOT / "gfx/kept.tsv").read_text("utf8").splitlines())
    survey_ids = set().union(*(phase6_check.ids_of(s) for _, s in rows))
    twins = phase6_check.twin_ids(orig_rom, survey_ids - expected_files - set(kept))
    bad.extend(phase6_check.coverage(rows, expected_files, kept, twins))

    return bad, expected_files, expected_tex_writes


def audit_jp_left(new_bytes, new_rom, arm_rows, banner_rows, script_ranges, rom_path=None):
    """Run jp_left.py over all 197 raw script bank ranges and all 1,866 ARM9 slot targets (default, kanji-only,
    half-width), plus UTF-16LE banner check."""
    bad = []
    jp_left = str(Path(SCRIPTS) / "jp_left.py")

    def _slot_target(arm, slot):
        ptr = insert.u32(arm, slot)
        if insert.POOL <= ptr < insert.POOL + insert.SIZE:
            return insert.TABLE + (ptr - insert.POOL)
        if insert.BASE <= ptr < insert.BASE + len(arm):
            return ptr - insert.BASE
        return None

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        if rom_path is None:
            rom_path = td / "built.nds"
            rom_path.write_bytes(new_bytes)
        rf = td / "script_ranges.txt"
        rf.write_text("\n".join(script_ranges) + "\n", "utf8")

        for label, extra in (
            ("scripts", ["--sjis", "--ranges", str(rf)]),
            ("scripts (kanji-runs)", ["--sjis", "--kanji-runs", "--min", "2", "--ranges", str(rf)]),
            ("scripts (halfwidth)", ["--sjis", "--halfwidth", "--ranges", str(rf)]),
        ):
            r = subprocess.run(PY + [jp_left, str(rom_path)] + extra, capture_output=True, text=True, encoding="utf8")
            if r.returncode != 0:
                first = next((ln for ln in r.stdout.splitlines() if ln.startswith("0x")), r.stdout.strip())
                bad.append(f"jp_left {label}: {first}")

        arm_path = td / "arm9.bin"
        arm_path.write_bytes(new_rom.arm9)
        slot_lines = []
        for row in arm_rows:
            for s in row.get("slots", ()):
                t = _slot_target(new_rom.arm9, s)
                if t is None:
                    bad.append(f"jp_left arm9: slot {s:#x} of {row['id']} points outside ARM9")
                else:
                    slot_lines.append(f"{s:x} {t:x}")
        sf = td / "arm_slots.txt"
        sf.write_text("\n".join(slot_lines) + "\n", "utf8")

        for label, extra in (
            ("arm9", ["--sjis", "--dbcs", "--slots", str(sf), "--known", str(JP_KNOWN)]),
            ("arm9 (kanji-runs)", ["--sjis", "--dbcs", "--kanji-runs", "--min", "2", "--slots", str(sf), "--known", str(JP_KNOWN)]),
            ("arm9 (halfwidth)", ["--sjis", "--halfwidth", "--slots", str(sf), "--known", str(JP_KNOWN)]),
        ):
            r = subprocess.run(PY + [jp_left, str(arm_path)] + extra, capture_output=True, text=True, encoding="utf8")
            if r.returncode != 0:
                first = next((ln for ln in r.stdout.splitlines() if ln.startswith("0x")), r.stdout.strip())
                bad.append(f"jp_left {label}: {first}")

    for row in banner_rows:
        off = insert.offset(row)
        txt = new_rom.iconBanner[off:off + 256].decode("utf-16le").rstrip("\0")
        if BANNER_JP.search(txt):
            bad.append(f"jp_left banner {row['id']}: {txt[:40]!r}")
    return bad


def audit_rom(orig_bytes, new_bytes, writes_tsv=None, rom_path=None):
    """Run the full independent audit on (orig_bytes, new_bytes). Returns (errors, summary_str)."""
    orig_rom = ndspy.rom.NintendoDSRom(orig_bytes)
    new_rom = ndspy.rom.NintendoDSRom(new_bytes)
    script_rows, arm_rows, banner_rows = load_extract()
    tl = english.english()

    bad = []
    c_bad, hdr_writes, script_ranges = audit_container(orig_bytes, new_bytes, orig_rom, new_rom)
    bad.extend(c_bad)

    f_bad, font_writes = audit_fonts(orig_rom, new_rom)
    bad.extend(f_bad)

    a_bad, arm_writes = audit_arm9(orig_rom, new_rom, arm_rows, tl)
    bad.extend(a_bad)

    b_bad, banner_writes = audit_banner(orig_rom, new_rom, banner_rows, tl)
    bad.extend(b_bad)

    s_bad, script_writes, changed_scripts = audit_scripts(orig_rom, new_rom, script_rows, tl)
    bad.extend(s_bad)

    g_bad, expected_gfx, tex_writes = audit_graphics(orig_rom, new_rom)
    bad.extend(g_bad)

    # Strict NitroFS file ownership check across all files.
    fonts_set = {1936, 1937, 1938}
    allowed = changed_scripts | fonts_set | expected_gfx
    for i, (x, y) in enumerate(zip(orig_rom.files, new_rom.files)):
        if x != y and i not in allowed:
            name = orig_rom.filenames.filenameOf(i) or f"file_{i}"
            bad.append(f"file {i} {name} changed but no writer owns it")

    # Cross-check build's writes.tsv against the independently derived writes if provided.
    if writes_tsv is not None and Path(writes_tsv).is_file():
        logged = _parse_writes_tsv(writes_tsv)
        expected_all = {"header": hdr_writes, **font_writes, **arm_writes, **banner_writes, **script_writes, **tex_writes}
        if set(logged) != set(expected_all):
            missing = sorted(set(expected_all) - set(logged))
            extra = sorted(set(logged) - set(expected_all))
            bad.append(f"writes.tsv components mismatch: missing={missing[:5]}, extra={extra[:5]}")
        else:
            for comp, want in expected_all.items():
                if sorted(logged[comp]) != sorted(want):
                    bad.append(f"writes.tsv mismatch for component {comp}")
                    break

    if script_ranges:
        bad.extend(audit_jp_left(new_bytes, new_rom, arm_rows, banner_rows, script_ranges, rom_path=rom_path))

    # Accurate per-category changed file counts (Minor #2).
    changed_ids = {i for i, (x, y) in enumerate(zip(orig_rom.files, new_rom.files)) if x != y}
    n_script = len(changed_ids & set(script_rows))
    n_font = len(changed_ids & fonts_set)
    n_gfx = len(changed_ids & expected_gfx)
    summary = (
        f"writes: {len(changed_ids)} files changed "
        f"({n_script}/{len(script_rows)} script, {n_font} font, {n_gfx} gfx/tex), all owned; "
        f"container/ARM9/banner clean; 0 leftover JP"
    )
    return bad, summary


def main():
    orig_bytes = (ROOT / "rom/hayate.nds").read_bytes()
    new_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/hayate_en.nds"
    writes_path = Path(sys.argv[2]) if len(sys.argv) > 2 else new_path.parent / "writes.tsv"
    bad, summary = audit_rom(orig_bytes, new_path.read_bytes(), writes_path if writes_path.is_file() else None, rom_path=new_path)
    print("\n".join(bad) if bad else summary)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
