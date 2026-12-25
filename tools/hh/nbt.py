"""Little-endian NBT, as used by Bedrock .mcstructure files and level.dat."""
import struct
class Byte(int): pass
class Long(int): pass
class Float(float): pass
class IntList(list): pass     # plain list of ints written as TAG_List of TAG_Int, fast path
def _s(b): b = b.encode(); return struct.pack("<H", len(b)) + b
def tag(v):
    if isinstance(v, (bool, Byte)): return 1
    if isinstance(v, Long): return 4
    if isinstance(v, int): return 3
    if isinstance(v, float): return 5
    if isinstance(v, str): return 8
    if isinstance(v, (list, tuple)): return 9
    if isinstance(v, dict): return 10
    raise TypeError(type(v))
def body(v):
    t = tag(v)
    if t == 1: return struct.pack("<b", int(v))
    if t == 3: return struct.pack("<i", v)
    if t == 4: return struct.pack("<q", v)
    if t == 5: return struct.pack("<f", v)
    if t == 8: return _s(v)
    if t == 9:
        if isinstance(v, IntList): return b"\x03" + struct.pack("<i", len(v)) + struct.pack(f"<{len(v)}i", *v)
        return (bytes([tag(v[0])]) if v else b"\0") + struct.pack("<i", len(v)) + b"".join(map(body, v))
    return b"".join(bytes([tag(x)]) + _s(k) + body(x) for k, x in v.items()) + b"\0"
def dump(v, name=""): return b"\x0a" + _s(name) + body(v)
def load(b):
    p = 0
    def rd(f): nonlocal p; n = struct.calcsize("<" + f); r = struct.unpack_from("<" + f, b, p); p += n; return r[0]
    def st(): nonlocal p; n = rd("H"); r = b[p:p + n].decode("utf-8", "replace"); p += n; return r
    def val(t):
        if t == 1: return Byte(rd("b"))
        if t == 2: return rd("h")
        if t == 3: return rd("i")
        if t == 4: return Long(rd("q"))
        if t == 5: return Float(rd("f"))
        if t == 6: return rd("d")
        if t == 7: n = rd("i"); return [rd("b") for _ in range(n)]
        if t == 8: return st()
        if t == 9: k = rd("b"); n = rd("i"); return [val(k) for _ in range(n)]
        if t == 10:
            o = {}
            while (k := rd("b")): n = st(); o[n] = val(k)
            return o
        if t == 11: n = rd("i"); return [rd("i") for _ in range(n)]
        raise ValueError(t)
    t = rd("b"); st(); return val(t)
