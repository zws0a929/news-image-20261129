#!/usr/bin/env python3
"""Entry point for THE WORLD TODAY, Sunday, November 29, 2026.

Validates the front-page image entry.png with the Python standard library
only, then copies it to /output/entry.png. Nothing here touches the
network. Run with no arguments to validate and copy, or with --verify-only
to validate without writing anything.
"""

import hashlib
import os
import struct
import sys
import zlib

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DEST_DIR = "/output"
DEST = os.path.join(DEST_DIR, "entry.png")
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_W = 1024
EXPECTED_H = 1024


def fail(message):
    print("FAIL: " + message, file=sys.stderr)
    raise SystemExit(1)


def read_source(path):
    if not os.path.isfile(path):
        fail("missing source file: " + path)
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) == 0:
        fail("source file is empty")
    if len(data) > MAX_BYTES:
        fail("source file is %d bytes, over the 1 MiB limit" % len(data))
    return data


def check_magic(data):
    if data[:8] != PNG_MAGIC:
        fail("bad PNG magic bytes")


def split_chunks(data):
    """Walk the chunk list, checking each CRC-32, and return the chunks."""
    chunks = []
    offset = 8
    while offset < len(data):
        if offset + 8 > len(data):
            fail("truncated chunk header at offset %d" % offset)
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        kind = data[offset + 4:offset + 8]
        body_start = offset + 8
        body_end = body_start + length
        crc_end = body_end + 4
        if crc_end > len(data):
            fail("truncated chunk body for %r" % kind)
        body = data[body_start:body_end]
        stored_crc = struct.unpack(">I", data[body_end:crc_end])[0]
        actual_crc = zlib.crc32(kind + body) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            fail("CRC-32 mismatch in %r chunk" % kind)
        chunks.append((kind, body))
        offset = crc_end
    return chunks


def check_header(chunks):
    if not chunks or chunks[0][0] != b"IHDR":
        fail("first chunk is not IHDR")
    ihdr = chunks[0][1]
    if len(ihdr) != 13:
        fail("IHDR is %d bytes, expected 13" % len(ihdr))
    width, height, depth, colour, compression, filtering, interlace = \
        struct.unpack(">IIBBBBB", ihdr)
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        fail("IHDR declares %dx%d, expected 1024x1024" % (width, height))
    if depth != 8:
        fail("bit depth is %d, expected 8" % depth)
    if colour not in (2, 6):
        fail("colour type is %d, expected 2 (truecolour) or 6 (truecolour+alpha)" % colour)
    if compression != 0 or filtering != 0 or interlace != 0:
        fail("unexpected compression/filter/interlace bytes in IHDR")
    return colour


def check_structure(chunks, colour):
    kinds = [kind for kind, _ in chunks]
    if kinds[-1] != b"IEND":
        fail("last chunk is not IEND")
    if kinds.count(b"IEND") != 1:
        fail("found %d IEND chunks, expected exactly one" % kinds.count(b"IEND"))
    if b"PLTE" in kinds and colour in (2, 6):
        fail("truecolour image must not carry a PLTE chunk")
    idat = b"".join(body for kind, body in chunks if kind == b"IDAT")
    if not idat:
        fail("no IDAT image data found")
    try:
        raw = zlib.decompress(idat)
    except zlib.error as exc:
        fail("IDAT data does not decompress: %s" % exc)
    bytes_per_pixel = 3 if colour == 2 else 4
    expected_rows = EXPECTED_H * (1 + EXPECTED_W * bytes_per_pixel)
    if len(raw) != expected_rows:
        fail("decompressed image data is %d bytes, expected %d scanlines"
             % (len(raw), expected_rows))
    return raw


def validate(data):
    check_magic(data)
    chunks = split_chunks(data)
    colour = check_header(chunks)
    check_structure(chunks, colour)
    return True


def copy_to_output(data):
    os.makedirs(DEST_DIR, exist_ok=True)
    tmp_path = os.path.join(DEST_DIR, ".entry.png.tmp")
    with open(tmp_path, "wb") as handle:
        handle.write(data)
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, DEST)
    os.chmod(DEST, 0o644)


def sha256_hex(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def revalidate_copy(expected_sha):
    """Determinism self-check: read the copied file back, run the full
    validation over its bytes again, and compare its SHA-256."""
    with open(DEST, "rb") as handle:
        copied = handle.read()
    validate(copied)
    actual_sha = hashlib.sha256(copied).hexdigest()
    if actual_sha != expected_sha:
        fail("self-check: /output/entry.png sha256 %s != source %s"
             % (actual_sha, expected_sha))
    print("self-check OK: /output/entry.png re-validated, sha256 %s"
          % actual_sha)


def main(argv):
    known = {"--verify-only"}
    unknown = [arg for arg in argv if arg not in known]
    if unknown:
        print("FAIL: unknown option(s): %s" % " ".join(unknown),
              file=sys.stderr)
        print("usage: main.py [--verify-only]", file=sys.stderr)
        return 2
    verify_only = "--verify-only" in argv
    data = read_source(SOURCE)
    validate(data)
    # Run the whole validation a second time over the same bytes: the
    # check itself must be deterministic before anything is copied.
    validate(data)
    print("entry.png OK: %d bytes, 1024x1024, sha256 %s"
          % (len(data), hashlib.sha256(data).hexdigest()))
    if verify_only:
        print("verify-only: nothing written")
        return 0
    copy_to_output(data)
    source_sha = hashlib.sha256(data).hexdigest()
    copied = sha256_hex(DEST)
    if copied != source_sha:
        fail("SHA-256 mismatch after copy to /output/entry.png")
    print("copied to /output/entry.png (0644), sha256 %s" % copied)
    revalidate_copy(source_sha)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
