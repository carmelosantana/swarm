"""Small lossless GIF89a writer tuned for flat pixel art.

Pixels that did not change may be written either as themselves or as
"transparent", whichever keeps the current LZW match going. On 2x dithered art
this roughly halves what Pillow's encoder produces.
"""
import struct


def _lzw(px, same, trans, bits, prefer_trans):
    """Encode `px`; where same[i] is true the encoder may emit `trans` instead."""
    clear, end = 1 << bits, (1 << bits) + 1
    out, acc, nacc = bytearray(), 0, 0
    size, nxt, table = bits + 1, end + 1, {}
    acc, nacc = clear, size
    cur = None
    for c, s in zip(px, same):
        if cur is None:
            cur = trans if s else c
            continue
        a, b = (trans, c) if prefer_trans else (c, trans)
        if s:
            hit = table.get(cur << 4 | a)
            if hit is None:
                hit = table.get(cur << 4 | b)
            c = trans
        else:
            hit = table.get(cur << 4 | c)
        if hit is not None:
            cur = hit
            continue
        acc |= cur << nacc
        nacc += size
        if nxt < 4096:
            table[cur << 4 | c] = nxt
            if nxt == 1 << size and size < 12:
                size += 1
            nxt += 1
        else:
            acc |= clear << nacc
            nacc += size
            size, nxt, table = bits + 1, end + 1, {}
        while nacc >= 8:
            out.append(acc & 255)
            acc >>= 8
            nacc -= 8
        cur = c
    acc |= cur << nacc
    nacc += size
    if nxt == 1 << size and size < 12:  # decoder adds one more entry here
        size += 1
    acc |= end << nacc
    nacc += size
    while nacc > 0:
        out.append(acc & 255)
        acc >>= 8
        nacc -= 8
    return bytes(out)


def write_gif(path, size, palette, frames):
    """frames: list of (index bytes, duration ms). palette: list of RGB tuples."""
    w, h = size
    trans = len(palette)
    bits = max(2, trans.bit_length())
    table = b"".join(bytes(c) for c in palette) + bytes(palette[0]) * ((1 << bits) - trans)
    out = bytearray(b"GIF89a" + struct.pack("<HHBBB", w, h, 0xF0 | bits - 1, 0, 0) + table)
    out += b"\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00"
    prev = None
    for data, ms in frames:
        if prev is None:
            x0, y0, x1, y1 = 0, 0, w, h
        else:
            rows = [y for y in range(h) if data[y * w:y * w + w] != prev[y * w:y * w + w]] or [0]
            y0, y1 = rows[0], rows[-1] + 1
            x0, x1 = w, 1
            for y in rows:
                a, b = data[y * w:y * w + w], prev[y * w:y * w + w]
                d = [i for i in range(w) if a[i] != b[i]]
                if d:
                    x0, x1 = min(x0, d[0]), max(x1, d[-1] + 1)
            x0 = min(x0, x1 - 1)
        crop = b"".join(data[y * w + x0:y * w + x1] for y in range(y0, y1))
        if prev is None:
            same = bytes(len(crop))
        else:
            old = b"".join(prev[y * w + x0:y * w + x1] for y in range(y0, y1))
            same = bytes(a == b for a, b in zip(crop, old))
        body = min((_lzw(crop, same, trans, bits, p) for p in ((False, True) if prev else (False,))),
                   key=len)
        out += b"\x21\xF9\x04" + struct.pack("<BHB", 0x05, ms // 10, trans) + b"\x00"
        out += b"\x2C" + struct.pack("<HHHHB", x0, y0, x1 - x0, y1 - y0, 0) + bytes([bits])
        for i in range(0, len(body), 255):
            out += bytes([len(body[i:i + 255])]) + body[i:i + 255]
        out += b"\x00"
        prev = data
    out += b"\x3B"
    with open(path, "wb") as f:
        f.write(out)
    return len(out)
