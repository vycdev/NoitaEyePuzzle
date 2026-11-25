"""Occurrence-based double constraints and L1249 practice key replay."""
from ft1578_runtime import ROOT

WORK = ROOT / "generated/soundsym_1786"
ASSETS = WORK / "assets"


def observations(crib, cipher, alphabet):
    """Track which fully supplied transitions repeat their emitted glyph."""
    pairs = [[set() for _ in range(alphabet)] for _ in range(2)]
    for text, glyphs in zip(crib, cipher, strict=True):
        for x, y, left, right in zip(text, text[1:], glyphs, glyphs[1:]):
            if x is not None and y is not None:
                pairs[int(left == right)][x].add(y)
    return tuple(tuple(frozenset(row) for row in bank) for bank in pairs)


def shape(row, letter, n):
    if sorted(row) != list(range(n)):
        return False
    moved = [i for i, old in enumerate(row) if i != old]
    return (not moved or letter != 0 and
            (len(moved) == 3 or len(moved) == 4 and all(row[row[i]] == i for i in moved)))


def allowed_mask(n, letter, readers, pairs):
    banned, required = (bank[letter] for bank in pairs)
    old = readers[letter]
    full = (1 << n) - 1
    site_letter = dict(zip(readers, range(len(readers)), strict=True))
    return [(full ^ (1 << old) if y in banned else full)
            & ((1 << old) if y in required else full)
            for y in map(site_letter.get, range(n))]


def legal(row, letter, readers, n, pairs):
    if not shape(row, letter, n):
        return False
    banned, required = (bank[letter] for bank in pairs)
    old = readers[letter]
    return (all((row[readers[y]] + 1) % n != old for y in banned)
            and all((row[readers[y]] + 1) % n == old for y in required))


def root_request(case, path, cap):
    from cs1464_engine import prefix_packet

    prefix_packet(case, path, cap)
    lines = path.read_text().splitlines(keepends=True)
    pairs = observations(case.crib, case.ciphertext, case.a)
    entries = [(relation, x, y) for relation, bank in enumerate(pairs)
               for x, targets in enumerate(bank) for y in sorted(targets)]
    lines[case.a + 2:case.a + 2] = [" ".join(map(str, case.readers)) + "\n", f"{len(entries)}\n",
                                    *(f"{r} {x} {y}\n" for r, x, y in entries)]
    path.write_text("".join(lines))


def root_export(packet, output):
    from unittest.mock import patch

    import ch1704_native
    import ws1709_worker

    with patch.object(ch1704_native, "prefix_packet", root_request):
        ws1709_worker.NATIVE = ASSETS / "sound-root.dylib"
        ws1709_worker.export_root(packet, output)


def root_source(source):
    # Apply the same platform/root-only adaptations as ch1704_native.build.
    # The old reader-adjacency constraints are removed from both initial masks
    # and move-bank synchronization. Packet-derived constraints are then added.
    replacements = (
        ("for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)",
         "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"),
        ("readers.resize(a);for(int x=0;x<a;++x)readers[x]=(n==83&&a==27)?3*x:n*x/a;",
         "readers.resize(a);for(int& site:readers)if(!(in>>site)||site<0||site>=n)"
         'throw runtime_error("bad reader site");'),
        ("int main(int argc,char**argv)", 'extern "C" int ch1704_root(int argc,char**argv)'),
        ("  int edges,obs;in>>states>>edges>>obs;", """
  int pair_count;
  if(!(in>>pair_count)||pair_count<0)throw runtime_error("bad pair count");
  vector<tuple<int,int,int>> supplied_pairs(pair_count);
  for(auto& [same,x,y]:supplied_pairs)
   if(!(in>>same>>x>>y)||same<0||same>1||x<0||x>=a||y<0||y>=a)
    throw runtime_error("bad supplied pair");
  int edges,obs;in>>states>>edges>>obs;"""),
        ("  for(int x=0;x<a;++x)for(int j=0;j<a;++j)ok=reduce(ix(x,readers[j]),full&~(Mask(1)<<readers[x]))&&ok;",
         """  for(auto [same,x,y]:supplied_pairs){
   Mask glyph=Mask(1)<<readers[x];
   ok=reduce(ix(x,readers[y]),same?glyph:full&~glyph)&&ok;
  }"""),
        ("   for(int r:readers)structural[r]&=~(Mask(1)<<readers[x]);\n", ""),
        ("    if(any_of(readers.begin(),readers.end(),[&](int r){return (row[r]+1)%n==readers[x];}))\n"
         '     throw runtime_error("illegal bank reader adjacency");\n', ""),
    )
    for old, new in replacements:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    for marker, tail in (("::lp.resize(", 'throw runtime_error("bad LM");'),
                         ("slp.resize(sz);", 'throw runtime_error("bad S model");')):
        assert source.count(marker) == source.count(tail) == 1
        start = source.index(marker)
        end = source.index(tail, start) + len(tail)
        source = source[:start] + "if(!root_only){" + source[start:end] + "}" + source[end:]
    return source


def landing_bans(n, readers, pairs, letter):
    absent, required = (bank[letter] for bank in pairs)
    rejected = {readers[y] for y in absent}
    if len(required) == 1:
        rejected.update(set(range(n)) - {readers[next(iter(required))]})
    elif required:
        rejected.update(range(n))
    return sorted(rejected)


def ranks(path, packet, weights, rule, *, limit=128, reference=None):
    from ctypes import CDLL, POINTER, byref, c_int
    import numpy as np

    native = CDLL(str(path)).sd1786_rank
    ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
    doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
    native.argtypes = [c_int, c_int, c_int, ints, c_int, doubles, c_int, ints,
                       POINTER(c_int), ints, POINTER(c_int)]
    native.restype = c_int
    readers, n = packet["sites"], packet["n"]
    pairs = observations(packet["crib"], packet["ciphertext"], packet["a"])
    menus, counts, true_ranks = [], [], []
    for x in range(packet["a"]):
        forbidden = readers if rule == "old" else landing_bans(n, readers, pairs, x)
        banned = np.asarray(forbidden, dtype=np.intc)
        row = np.asarray([] if reference is None else reference[x], dtype=np.intc)
        block = np.empty((limit, n), dtype=np.intc)
        count, rank = c_int(), c_int(reference is not None)
        size = native(n, x, (readers[x] - 1) % n, banned, len(banned),
                      np.ascontiguousarray(weights[x]), limit, block, byref(count), row, byref(rank))
        menus.append(block[:size].tolist())
        counts.append(count.value)
        true_ranks.append(rank.value if rank.value > 0 else None)
    return menus, counts, true_ranks


def certify(packet, key, rule):
    """Replay the nine practice messages independently in both directions."""
    from fm1577_common import decrypt, encrypt, legal as legacy
    from nj1606_common import LENGTHS, TOTAL

    n, a, readers = (packet[k] for k in ("n", "a", "sites"))
    q, rows, text = (key[k] for k in ("q", "T", "plaintext"))
    assert len(readers) == len(set(readers)) == a and all(0 <= s < n for s in readers)
    assert sorted(q) == list(range(n)) and len(rows) == a
    assert all(shape(row, x, n) for x, row in enumerate(rows))
    legacy_legal = all(legacy(row, x, readers, "L1249", n) for x, row in enumerate(rows))
    assert rule == "sound" or legacy_legal
    assert all(q[i] == glyph for i, glyph in packet["names"])
    assert all(rows[x] == row for x, row in packet["moves"])
    assert tuple(map(len, text)) == tuple(map(len, packet["ciphertext"])) == LENGTHS
    assert all(known is None or x == known
               for body, crib in zip(text, packet["crib"], strict=True)
               for x, known in zip(body, crib, strict=True))
    assert encrypt(text, q, rows, readers) == packet["ciphertext"]
    assert decrypt(packet["ciphertext"], q, rows, readers) == text
    for body, cipher in zip(text, packet["ciphertext"], strict=True):
        deck = q[:]
        for x in body:
            deck = [deck[(source + 1) % n] for source in rows[x]]
        for x, glyph in zip(reversed(body), reversed(cipher), strict=True):
            previous = [None] * n
            for target, source in enumerate(rows[x]):
                previous[(source + 1) % n] = deck[target]
            assert previous[readers[x]] == glyph
            deck = previous
        assert deck == q
    return dict(messages=9, letters=TOTAL, forward=True, decoded=True, reverse=True,
                legacy_legal=legacy_legal)
