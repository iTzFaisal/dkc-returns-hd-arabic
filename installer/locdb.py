"""Reader/writer for DKCR HD's `Localization` MonoBehaviour (resources.assets, class dk3ds.Localization).

The build is IL2CPP with stripped typetrees, so the layout is parsed by hand:

  MonoBehaviour header: m_GameObject PPtr, m_Enabled, m_Script PPtr, m_Name
  languages: int n, n x int64 rid       (SerializeReference, one LanguageData per language slot, -2 = null)
  registry:  int version(2), int count, count x {int64 rid, string class, string ns, string asm, data}
    LanguageData:             u32 lang, int n, n x int64 rid  (items, same order for every language)
    SingleLanguageDataItem:   string text, u32 key, string category, u32 a, u32 b
    MultipleLanguageDataItem: u32 key, int n, n x int64 rid  (variants, e.g. per platform / per character)
Strings are int32 length + UTF-8, padded to 4 bytes.
"""
import struct
from dataclasses import dataclass, field


class Reader:
    def __init__(self, b, pos=0):
        self.b, self.p = b, pos

    def u32(self):
        v = struct.unpack_from("<I", self.b, self.p)[0]; self.p += 4; return v

    def i32(self):
        v = struct.unpack_from("<i", self.b, self.p)[0]; self.p += 4; return v

    def i64(self):
        v = struct.unpack_from("<q", self.b, self.p)[0]; self.p += 8; return v

    def raw(self, n):
        v = self.b[self.p:self.p + n]; self.p += n; return v

    def s(self):
        n = self.i32()
        v = self.b[self.p:self.p + n].decode("utf-8")
        self.p += (n + 3) & ~3
        return v


class Writer:
    def __init__(self):
        self.parts = []

    def u32(self, v): self.parts.append(struct.pack("<I", v))
    def i32(self, v): self.parts.append(struct.pack("<i", v))
    def i64(self, v): self.parts.append(struct.pack("<q", v))
    def raw(self, v): self.parts.append(v)

    def s(self, v):
        e = v.encode("utf-8")
        self.parts.append(struct.pack("<i", len(e)) + e + b"\0" * (-len(e) & 3))

    def bytes(self):
        return b"".join(self.parts)


@dataclass
class Ref:
    rid: int
    cls: str
    ns: str
    asm: str
    # LanguageData / MultipleLanguageDataItem
    refs: list = field(default_factory=list)
    # SingleLanguageDataItem
    text: str = ""
    key: int = 0
    category: str = ""
    a: int = 0
    b: int = 0


class LocDB:
    def __init__(self, data: bytes):
        r = Reader(data)
        # header up to the end of m_Name
        r.raw(12); r.raw(4); r.raw(12); self.name = r.s()
        self.header = data[:r.p]
        n = r.i32()
        self.languages = [r.i64() for _ in range(n)]
        self.version = r.i32()
        cnt = r.i32()
        self.refs = []
        for _ in range(cnt):
            ref = Ref(r.i64(), r.s(), r.s(), r.s())
            if ref.cls == "LanguageData" or ref.cls == "MultipleLanguageDataItem":
                ref.key = r.u32()  # LanguageData: language id; Multiple: key hash
                ref.refs = [r.i64() for _ in range(r.i32())]
            elif ref.cls == "SingleLanguageDataItem":
                ref.text = r.s(); ref.key = r.u32(); ref.category = r.s(); ref.a = r.u32(); ref.b = r.u32()
            elif ref.cls == "":
                pass
            else:
                raise ValueError(f"unknown class {ref.cls} at {r.p:#x}")
            self.refs.append(ref)
        self.tail = data[r.p:]
        self.by_rid = {x.rid: x for x in self.refs}

    def build(self) -> bytes:
        w = Writer()
        w.raw(self.header)
        w.i32(len(self.languages))
        for x in self.languages:
            w.i64(x)
        w.i32(self.version)
        w.i32(len(self.refs))
        for ref in self.refs:
            w.i64(ref.rid); w.s(ref.cls); w.s(ref.ns); w.s(ref.asm)
            if ref.cls in ("LanguageData", "MultipleLanguageDataItem"):
                w.u32(ref.key); w.i32(len(ref.refs)); [w.i64(x) for x in ref.refs]
            elif ref.cls == "SingleLanguageDataItem":
                w.s(ref.text); w.u32(ref.key); w.s(ref.category); w.u32(ref.a); w.u32(ref.b)
        w.raw(self.tail)
        return w.bytes()

    def entries(self, slot):
        """Yield (id, SingleLanguageDataItem Ref) for every text entry of a slot, in order.
        Ids: `NNNN` (item position) or `NNNN.J` (variant J of a MultipleLanguageDataItem)."""
        for i, it in enumerate(self.language(slot)):
            if it.cls == "SingleLanguageDataItem":
                yield f"{i:04d}", it
            else:
                for j, rid in enumerate(it.refs):
                    yield f"{i:04d}.{j}", self.by_rid[rid]

    def language(self, slot):
        """[(position, item Ref)] for one language slot; Multiple items expanded to their variants."""
        rid = self.languages[slot]
        if rid not in self.by_rid:
            return None
        return [self.by_rid[x] for x in self.by_rid[rid].refs]


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    data = open(sys.argv[1], "rb").read()
    db = LocDB(data)
    assert db.build() == data, "round trip mismatch"
    print("round trip OK;", len(db.refs), "refs; tail", len(db.tail), "bytes")
    for slot, rid in enumerate(db.languages):
        items = db.language(slot)
        if items is None:
            print(slot, "null"); continue
        sample = [it for it in items if it.cls == "SingleLanguageDataItem" and not it.text.startswith("\\")][1:4]
        kinds = sum(it.cls == "MultipleLanguageDataItem" for it in items)
        print(slot, "lang", db.by_rid[rid].key, len(items), f"multi={kinds}", [s.text[:30] for s in sample])
