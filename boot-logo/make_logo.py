#!/usr/bin/env python3
"""
Make a WikiThing boot screen for a Car Thing from a backup of its own boot
logo area.

    pip3 install pillow numpy fonttools brotli
    adb shell 'dd if=/dev/logo of=/tmp/logo.img bs=1M' && adb pull /tmp/logo.img logo-original.img
    python3 make_logo.py logo-original.img

Writes logo-wikithing.img (same as the original, with only the startup
picture replaced) and logo-checksums.txt for install-logo.sh.

The Car Thing's logo area is an Amlogic "AML_RES" pack of 480x800 16-bit
BMPs; the startup picture is the one named "bootup_spotify". Everything else
(the low-power and reflash pictures) is copied byte for byte.
"""
import hashlib, io, os, struct, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "app", "fonts", "linux-libertine-regular.woff2")
TEXT, SIZE = "WikiThing", 112
STARTUP = b"bootup_spotify"


def font_path():
    ttf = os.path.join(HERE, ".linux-libertine.ttf")
    if not os.path.exists(ttf):
        f = TTFont(FONT); f.flavor = None; f.save(ttf)
    return ttf


def picture():
    W, H = 800, 480                       # drawn landscape, stored rotated
    im = Image.new("RGB", (W, H), (0, 0, 0))
    dr = ImageDraw.Draw(im)
    font = ImageFont.truetype(font_path(), SIZE)
    bb = dr.textbbox((0, 0), TEXT, font=font)
    dr.text((round((W - (bb[2] - bb[0])) / 2 - bb[0]), round((H - (bb[3] - bb[1])) / 2 - bb[1])),
            TEXT, font=font, fill=(255, 255, 255))
    return im


def encode(img, header):
    p = np.array(img.convert("RGB")).astype(np.uint16)
    px = ((p[..., 0] >> 3) << 11) | ((p[..., 1] >> 2) << 5) | (p[..., 2] >> 3)
    return header + px[::-1].astype("<u2").tobytes()


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "logo-original.img"
    o = open(src, "rb").read()
    if o[8:16] != b"AML_RES!":
        sys.exit("STOP: this doesn't look like a Car Thing logo backup (no AML_RES header).")
    count = struct.unpack("<I", o[20:24])[0]
    items = []
    for i in range(count):
        e = 0x40 + i * 0x40
        f = struct.unpack("<8I", o[e:e + 32])
        name = o[e + 0x20:e + 0x40].split(b"\0")[0]
        if f[0] != 0x27051956 or zlib.crc32(o[f[3]:f[3] + f[2]]) != f[6]:
            sys.exit("STOP: the backup's picture %d is damaged or unfamiliar." % i)
        items.append((e, f, name))
    target = [it for it in items if it[2] == STARTUP]
    if not target:
        sys.exit("STOP: no startup picture named %s in this backup." % STARTUP.decode())
    e, f, _ = target[0]
    size, start = f[2], f[3]
    orig = o[start:start + size]
    if orig[:2] != b"BM" or struct.unpack("<iiHHI", orig[18:34]) != (480, 800, 1, 16, 3) \
            or struct.unpack("<III", orig[54:66]) != (0xF800, 0x07E0, 0x001F):
        sys.exit("STOP: the startup picture isn't the expected 480x800 RGB565 bitmap.")
    header = orig[:struct.unpack("<I", orig[10:14])[0]]
    # Encoder self-test: re-encoding the original picture must give the same bytes.
    if encode(Image.open(io.BytesIO(orig)), header) != orig:
        sys.exit("STOP: self-test failed; not writing anything.")

    blob = encode(picture().rotate(-90, expand=True), header)
    assert len(blob) == size
    d = bytearray(o)
    d[start:start + size] = blob
    d[e + 0x18:e + 0x1c] = struct.pack("<I", zlib.crc32(blob))
    n = bytes(d)
    # Only the picture and its checksum may differ from the original.
    for i in range(len(n)):
        if n[i] != o[i] and not (start <= i < start + size or e + 0x18 <= i < e + 0x1c):
            sys.exit("STOP: unexpected difference at byte %d." % i)
    for ee, ff, _ in items:
        g = struct.unpack("<8I", n[ee:ee + 32])
        assert zlib.crc32(n[g[3]:g[3] + g[2]]) == g[6]

    open("logo-wikithing.img", "wb").write(n)
    picture().save("logo-preview.png")
    md5 = lambda b: hashlib.md5(b).hexdigest()
    with open("logo-checksums.txt", "w") as fh:
        fh.write("ORIGINAL=%s\nWIKITHING=%s\n" % (md5(o), md5(n)))
    print("OK: wrote logo-wikithing.img, logo-preview.png and logo-checksums.txt")


if __name__ == "__main__":
    main()
