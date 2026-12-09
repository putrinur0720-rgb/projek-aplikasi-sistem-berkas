def compress(data: bytes):
    out = bytearray()
    i = 0
    while i < len(data):
        count = 1
        while i + count < len(data) and data[i + count] == data[i] and count < 255:
            count += 1
        out.extend((count, data[i]))
        i += count
    return bytes(out), {}

def decompress(payload: bytes, metadata: dict, original_size: int):
    if len(payload) % 2:
        raise ValueError("Data RLE rusak: panjang data tidak valid.")
    out = bytearray()
    for i in range(0, len(payload), 2):
        count, value = payload[i], payload[i + 1]
        if count == 0:
            raise ValueError("Data RLE rusak: ditemukan jumlah 0.")
        out.extend(bytes([value]) * count)
    if len(out) != original_size:
        raise ValueError("Ukuran hasil dekompresi RLE tidak sesuai.")
    return bytes(out)
