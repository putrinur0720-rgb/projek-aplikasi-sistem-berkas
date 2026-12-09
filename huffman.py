import heapq
import itertools

def _build_tree(freq):
    heap = []
    counter = itertools.count()
    for symbol, count in enumerate(freq):
        if count:
            heapq.heappush(heap, (count, next(counter), symbol))
    if not heap:
        return None
    if len(heap) == 1:
        count, order, symbol = heap[0]
        return (symbol, None, None)
    while len(heap) > 1:
        c1, _, n1 = heapq.heappop(heap)
        c2, _, n2 = heapq.heappop(heap)
        heapq.heappush(heap, (c1 + c2, next(counter), (None, n1, n2)))
    return heap[0][2]

def _codes(node, prefix="", result=None):
    if result is None:
        result = {}
    if node is None:
        return result
    if isinstance(node, int):
        result[node] = prefix or "0"
    else:
        symbol, left, right = node
        if symbol is not None:
            result[symbol] = prefix or "0"
        else:
            _codes(left, prefix + "0", result)
            _codes(right, prefix + "1", result)
    return result

def compress(data: bytes):
    freq = [0] * 256
    for b in data:
        freq[b] += 1
    if not data:
        return b"", {"frequencies": freq}
    tree = _build_tree(freq)
    codes = _codes(tree)
    bits = "".join(codes[b] for b in data)
    padding = (8 - len(bits) % 8) % 8
    bits += "0" * padding
    out = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
    return out, {"frequencies": freq, "padding": padding}

def decompress(payload: bytes, metadata: dict, original_size: int):
    freq = metadata.get("frequencies")
    if not isinstance(freq, list) or len(freq) != 256:
        raise ValueError("Metadata Huffman tidak valid.")
    if original_size == 0:
        return b""
    tree = _build_tree(freq)
    if tree is None:
        raise ValueError("Pohon Huffman tidak valid.")
    if isinstance(tree, int):
        return bytes([tree]) * original_size
    if tree[0] is not None:
        return bytes([tree[0]]) * original_size
    bits = "".join(f"{b:08b}" for b in payload)
    padding = int(metadata.get("padding", 0))
    if padding:
        bits = bits[:-padding]
    out = bytearray()
    node = tree
    for bit in bits:
        node = node[1] if bit == "0" else node[2]
        if isinstance(node, int):
            out.append(node)
            if len(out) == original_size:
                break
            node = tree
    if len(out) != original_size:
        raise ValueError("Data Huffman rusak atau tidak lengkap.")
    return bytes(out)
