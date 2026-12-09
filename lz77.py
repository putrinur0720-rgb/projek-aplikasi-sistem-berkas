def compress(data: bytes):
    # Format token: 0 + 1 byte literal, atau 1 + 2 byte offset + 2 byte panjang.
    out = bytearray()
    i = 0
    window = 4095
    max_match = 255
    while i < len(data):
        best_len = 0
        best_offset = 0
        start = max(0, i - window)
        # Cari pola terpanjang pada jendela sebelumnya.
        for j in range(start, i):
            length = 0
            while (length < max_match and i + length < len(data)
                   and data[j + (length % (i - j))] == data[i + length]):
                length += 1
            if length > best_len:
                best_len = length
                best_offset = i - j
        if best_len >= 3:
            out.append(1)
            out.extend(best_offset.to_bytes(2, "big"))
            out.extend(best_len.to_bytes(2, "big"))
            i += best_len
        else:
            out.append(0)
            out.append(data[i])
            i += 1
    return bytes(out), {}

def decompress(payload: bytes, metadata: dict, original_size: int):
    out = bytearray()
    i = 0
    while i < len(payload):
        flag = payload[i]
        i += 1
        if flag == 0:
            if i >= len(payload):
                raise ValueError("Data LZ77 rusak.")
            out.append(payload[i])
            i += 1
        elif flag == 1:
            if i + 4 > len(payload):
                raise ValueError("Data LZ77 rusak.")
            offset = int.from_bytes(payload[i:i+2], "big")
            length = int.from_bytes(payload[i+2:i+4], "big")
            i += 4
            if offset == 0 or offset > len(out):
                raise ValueError("Referensi LZ77 tidak valid.")
            for _ in range(length):
                out.append(out[-offset])
        else:
            raise ValueError("Penanda token LZ77 tidak dikenal.")
    if len(out) != original_size:
        raise ValueError("Ukuran hasil dekompresi LZ77 tidak sesuai.")
    return bytes(out)
