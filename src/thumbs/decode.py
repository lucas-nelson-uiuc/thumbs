def decode_body(blob: bytes | None) -> str | None:
    if blob is None:
        return None
    i = blob.find(b"NSString")
    if i < 0:
        return None
    j = blob.find(b"\x2b", i + 8, i + 16)  # '+' marker precedes the length byte
    if j < 0:
        return None
    pos = j + 1
    b0 = blob[pos]
    if b0 == 0x81:    # 2-byte little-endian length
        n, start = int.from_bytes(blob[pos + 1:pos + 3], "little"), pos + 3
    elif b0 == 0x82:  # 4-byte little-endian length
        n, start = int.from_bytes(blob[pos + 1:pos + 5], "little"), pos + 5
    else:             # 1-byte length
        n, start = b0, pos + 1
    return blob[start:start + n].decode("utf-8", errors="replace")
