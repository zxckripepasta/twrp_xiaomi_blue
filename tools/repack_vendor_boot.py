#!/usr/bin/env python3
"""
Safe vendor_boot v4 repacker for Xiaomi Redmi A3 (blue).

Replaces ONLY the RECOVERY ramdisk fragment (type=2, name='recovery') while
keeping Fragment[0] (PLATFORM vendor modules + modules.load.recovery),
Fragment[2] (init_boot / Magisk 31.1!), DTB, and bootconfig BYTE-FOR-BYTE intact.

Usage:
  python tools/repack_vendor_boot.py \
      --base "C:\\Папка\\UnlockBootloader\\magisk_vendor_a15_patched.img" \
      --recovery-lz4 ramdisk-recovery.cpio.lz4 \
      --out "vendor_boot_twrp_test.img"
"""

import argparse
import hashlib
import os
import shutil
import struct
import subprocess
import sys

MAGIC = b"VNDRBOOT"
PARTITION_SIZE = 67108864  # 64 MiB (mmcblk0p26 / vendor_boot_a)
RAMDISK_TYPE_RECOVERY = 2
TYPE_NAMES = {0: "NONE", 1: "PLATFORM", 2: "RECOVERY", 3: "DLKM"}
LZ4_LEGACY_MAGIC = b"\x02\x21\x4c\x18"
LZ4_LEGACY_BLOCK_SIZE = 8 * 1024 * 1024  # 8 MiB


def align_up(n: int, page: int) -> int:
    return ((n + page - 1) // page) * page


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_vboot_v4(data: bytes):
    if data[:8] != MAGIC:
        raise ValueError(f"Not a VNDRBOOT image (magic={data[:8]!r})")
    hdr_ver, page_size, kaddr, raddr, vram_size = struct.unpack_from("<IIIII", data, 8)
    if hdr_ver != 4:
        raise ValueError(f"Expected vendor_boot header v4, got v{hdr_ver}")
    hdr_size, dtb_size, dtb_addr = struct.unpack_from("<IIQ", data, 2096)
    tbl_size, tbl_num, tbl_ent_size, bc_size = struct.unpack_from("<IIII", data, 2112)

    o_hdr_end = align_up(hdr_size, page_size)
    o_ram = o_hdr_end
    o_dtb = o_ram + align_up(vram_size, page_size)
    o_tbl = o_dtb + align_up(dtb_size, page_size)
    o_bc = o_tbl + align_up(tbl_size, page_size)

    hdr_raw = bytearray(data[:o_hdr_end])
    dtb_raw = data[o_dtb : o_dtb + dtb_size]
    bc_raw = data[o_bc : o_bc + bc_size]

    fragments = []
    for i in range(tbl_num):
        ent_off = o_tbl + i * tbl_ent_size
        ent = bytearray(data[ent_off : ent_off + tbl_ent_size])
        rsize, roff, rtype = struct.unpack_from("<III", ent, 0)
        rname = ent[12:44].split(b"\x00", 1)[0].decode("utf-8", "replace")
        blob = data[o_ram + roff : o_ram + roff + rsize]
        fragments.append({
            "index": i,
            "entry": ent,
            "type": rtype,
            "name": rname,
            "offset": roff,
            "size": rsize,
            "data": blob,
        })

    return {
        "page_size": page_size,
        "hdr_size": hdr_size,
        "tbl_size": tbl_size,
        "tbl_num": tbl_num,
        "tbl_ent_size": tbl_ent_size,
        "bc_size": bc_size,
        "hdr_raw": hdr_raw,
        "dtb_raw": dtb_raw,
        "bc_raw": bc_raw,
        "fragments": fragments,
    }


def compress_lz4_legacy_stored(cpio_bytes: bytes) -> bytes:
    """Fallback pure-Python LZ4-legacy frame writer using uncompressed literal tokens."""
    out = bytearray(LZ4_LEGACY_MAGIC)
    for start in range(0, len(cpio_bytes), LZ4_LEGACY_BLOCK_SIZE):
        chunk = cpio_bytes[start : start + LZ4_LEGACY_BLOCK_SIZE]
        blk = bytearray()
        n = len(chunk)
        if n < 15:
            blk.append(n << 4)
        else:
            blk.append(0xF0)
            rem = n - 15
            while rem >= 255:
                blk.append(255)
                rem -= 255
            blk.append(rem)
        blk.extend(chunk)
        out.extend(struct.pack("<I", len(blk)))
        out.extend(blk)
    return bytes(out)


def load_recovery_lz4(recovery_lz4: str = None, recovery_cpio: str = None) -> bytes:
    if recovery_lz4:
        blob = open(recovery_lz4, "rb").read()
        if blob[:4] != LZ4_LEGACY_MAGIC:
            raise ValueError(
                f"{recovery_lz4} does not start with LZ4 legacy magic "
                f"{LZ4_LEGACY_MAGIC.hex()} (got {blob[:4].hex()}). "
                "Use `lz4 -l -9 ramdisk-recovery.cpio ramdisk-recovery.cpio.lz4`."
            )
        return blob

    if recovery_cpio:
        lz4_bin = shutil.which("lz4")
        if lz4_bin:
            r = subprocess.run([lz4_bin, "-l", "-9", "-c", recovery_cpio], capture_output=True, check=True)
            if r.stdout[:4] != LZ4_LEGACY_MAGIC:
                raise ValueError("lz4 CLI did not emit legacy frame magic")
            return r.stdout
        print("[WARN] `lz4` CLI not found; checking python lz4 package...")
        try:
            import lz4.block  # type: ignore
            raw = open(recovery_cpio, "rb").read()
            out = bytearray(LZ4_LEGACY_MAGIC)
            for start in range(0, len(raw), LZ4_LEGACY_BLOCK_SIZE):
                chunk = raw[start : start + LZ4_LEGACY_BLOCK_SIZE]
                blk = lz4.block.compress(chunk, store_size=False)
                out.extend(struct.pack("<I", len(blk)))
                out.extend(blk)
            return bytes(out)
        except ImportError:
            print("[WARN] Using uncompressed LZ4-legacy literal blocks (larger output).")
            return compress_lz4_legacy_stored(open(recovery_cpio, "rb").read())

    raise ValueError("Specify either --recovery-lz4 or --recovery-cpio")


def build_vboot_v4(parsed, new_recovery_lz4: bytes, target_size: int = PARTITION_SIZE) -> bytes:
    page = parsed["page_size"]
    fragments = parsed["fragments"]
    rec_matches = [f for f in fragments if f["type"] == RAMDISK_TYPE_RECOVERY]
    if len(rec_matches) != 1:
        raise ValueError(f"Expected exactly 1 RECOVERY fragment (type=2), found {len(rec_matches)}")

    ramdisk_concat = bytearray()
    new_tbl = bytearray()
    for f in fragments:
        blob = new_recovery_lz4 if f["type"] == RAMDISK_TYPE_RECOVERY else f["data"]
        off = len(ramdisk_concat)
        size = len(blob)
        ramdisk_concat.extend(blob)
        ent = bytearray(f["entry"])
        struct.pack_into("<II", ent, 0, size, off)
        new_tbl.extend(ent)

    hdr = bytearray(parsed["hdr_raw"])
    # vendor_ramdisk_size is at header offset 24
    struct.pack_into("<I", hdr, 24, len(ramdisk_concat))

    out = bytearray()
    out.extend(hdr)
    out.extend(b"\x00" * (align_up(len(out), page) - len(out)))

    out.extend(ramdisk_concat)
    out.extend(b"\x00" * (align_up(len(out), page) - len(out)))

    out.extend(parsed["dtb_raw"])
    out.extend(b"\x00" * (align_up(len(out), page) - len(out)))

    out.extend(new_tbl)
    out.extend(b"\x00" * (align_up(len(out), page) - len(out)))

    out.extend(parsed["bc_raw"])
    out.extend(b"\x00" * (align_up(len(out), page) - len(out)))

    used = len(out)
    if used > target_size:
        raise ValueError(
            f"Repacked vendor_boot ({used} bytes) exceeds partition size ({target_size} bytes) "
            f"by {used - target_size} bytes!"
        )
    out.extend(b"\x00" * (target_size - used))
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description="Safe vendor_boot v4 repacker for Redmi A3 (blue)")
    ap.add_argument("--base", required=True, help="Base vendor_boot v4 image (e.g. magisk_vendor_a15_patched.img)")
    ap.add_argument("--recovery-lz4", help="New recovery ramdisk in LZ4 legacy format (02 21 4c 18)")
    ap.add_argument("--recovery-cpio", help="New uncompressed recovery ramdisk CPIO (will be LZ4-legacy compressed)")
    ap.add_argument("--out", help="Output repacked vendor_boot image path")
    ap.add_argument("--extract-recovery", help="Extract base RECOVERY fragment (LZ4 legacy) to this file")
    args = ap.parse_args()

    base_bytes = open(args.base, "rb").read()
    parsed = parse_vboot_v4(base_bytes)

    print(f"Base: {args.base} ({len(base_bytes)} bytes, sha256={sha256(base_bytes)[:16]}...)")
    print(f"  DTB size: {len(parsed['dtb_raw'])} bytes, sha256={sha256(parsed['dtb_raw'])[:16]}...")
    for f in parsed["fragments"]:
        tname = TYPE_NAMES.get(f["type"], str(f["type"]))
        print(f"  Frag[{f['index']}] {tname:8s} name={f['name']!r:11s} size={f['size']:>9d} sha256={sha256(f['data'])[:16]}...")

    if args.extract_recovery:
        rec = [f for f in parsed["fragments"] if f["type"] == RAMDISK_TYPE_RECOVERY][0]
        with open(args.extract_recovery, "wb") as rf:
            rf.write(rec["data"])
        print(f"Extracted RECOVERY fragment -> {args.extract_recovery} ({len(rec['data'])} bytes)")
        if not args.out:
            return

    if not args.out:
        ap.error("--out is required unless only --extract-recovery is used")

    new_rec = load_recovery_lz4(args.recovery_lz4, args.recovery_cpio)
    repacked = build_vboot_v4(parsed, new_rec, target_size=len(base_bytes))
    check = parse_vboot_v4(repacked)

    # Verify non-recovery fragments and DTB are byte-for-byte identical
    assert check["dtb_raw"] == parsed["dtb_raw"], "DTB mismatch!"
    assert check["bc_raw"] == parsed["bc_raw"], "bootconfig mismatch!"
    assert len(check["fragments"]) == len(parsed["fragments"]), "Fragment count mismatch!"
    for orig, new in zip(parsed["fragments"], check["fragments"]):
        if orig["type"] != RAMDISK_TYPE_RECOVERY:
            assert new["data"] == orig["data"], f"Fragment[{orig['index']}] unexpectedly modified!"

    # Calculate real unpadded payload size
    last_end = max(f["offset"] + f["size"] for f in check["fragments"])
    used_approx = align_up(check["hdr_size"], check["page_size"]) + align_up(last_end, check["page_size"]) + align_up(len(check["dtb_raw"]), check["page_size"]) + align_up(check["tbl_size"], check["page_size"]) + align_up(len(check["bc_raw"]), check["page_size"])

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "wb") as of:
        of.write(repacked)

    print(f"\nRepacked -> {args.out}")
    print(f"  Total size: {len(repacked)} bytes (used: {used_approx} B / free: {len(repacked) - used_approx} B)")
    print(f"  SHA256:     {sha256(repacked)}")
    print(f"  DTB intact: YES ({sha256(check['dtb_raw'])[:16]}...)")
    for f in check["fragments"]:
        tname = TYPE_NAMES.get(f["type"], str(f["type"]))
        tag = "REPLACED" if f["type"] == RAMDISK_TYPE_RECOVERY else "INTACT  "
        print(f"  Frag[{f['index']}] [{tag}] {tname:8s} name={f['name']!r:11s} size={f['size']:>9d} sha256={sha256(f['data'])[:16]}...")


if __name__ == "__main__":
    main()
