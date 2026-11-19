"""Build W4 root propagation and adapt hash-pinned opened practice packets."""
from dataclasses import asdict, replace
from pathlib import Path

from cl1466_engine import LayoutCase
from lb1394_common import PREFIXES
from sc1409_replay_io import native_input, pin, read, verify, write
from w4c1471_grade import w4_physical
from w4c1471_watch import WORK, Job, solo

ASSETS = Path("generated/cg1426/assets")
ROOT_EXE = WORK / "root_w4"


def case_for(packet):
    n, a, language = (packet[name] for name in ("n", "a", "language"))
    readers = [n * x // a for x in range(a)]
    assert packet["readers"] == readers
    return LayoutCase(n, a, {}, {0: list(range(n))}, packet["ciphertext"], packet["crib"],
                      str(ASSETS / f"lm_{language}.bin"), str(ASSETS / f"S_{language}.bin"), readers)


def encode_case(case):
    return asdict(case) | {"moves": list(case.moves.items()), "names": list(case.names.items())}


def save_case(label, case):
    path = WORK / "inputs" / f"{label}.json"
    write(path, encode_case(case))
    return path


def root_path(label):
    return WORK / "inputs" / f"{label}.root.json"


def with_prefixes(case, text, lengths):
    return replace(case, crib=[line[:count] + [None] * (len(line) - count)
                              for line, count in zip(text, lengths, strict=True)])


def load_practice(lane1, reports):
    freeze = read(reports / "PLANT_FREEZE.json")
    rows = {}
    for tag in ("fi0", "en1"):
        record = freeze["cases"][tag]
        specs = (record["rungs"]["50"]["packet"], record["answer"])
        source, answer = [verify(spec | {"path": str(lane1 / spec["path"])}) for spec in specs]
        case, key = case_for(read(source["path"])), read(answer["path"])
        assert sum(x is not None for line in case.crib for x in line) == 511
        w4_physical(case.packet(), key, key["plaintext"], case.names, case.moves)
        name = "pilot_" + tag
        packet = save_case(name, case)
        rows[name] = dict(source=source, answer=answer, packet=pin(packet), known=511)
        if tag == "en1":
            assert sum(PREFIXES) == 449
            profile = with_prefixes(case, key["plaintext"], PREFIXES)
            size = save_case("profile_en1", profile)
            rows["profile_en1"] = dict(packet=pin(size), known=449)
    return rows


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def build_root():
    """Add W4 as an exact restricted bank to the pinned native root."""
    header = Path("scripts/mb1405_moves.h").read_text()
    header = replace_once(header, "#include <tuple>",
                          '#include <tuple>\n#include "w4x1414_moves.h"')
    header = replace_once(header, "image[6][4]", "image[13][4]")
    header = replace_once(header, "{3,2,1,0}};", """{3,2,1,0}, {1,0,2,3},
                                         {1,2,3,0}, {1,3,0,2}, {2,0,3,1},
                                         {2,3,1,0}, {3,0,1,2}, {3,2,0,1}};""")
    header = replace_once(header, "kind() < 3 ? 3 : 4", "kind() == 6 ? 2 : kind() < 3 ? 3 : 4")
    header = replace_once(header, "    void restrict_bank(int x,",
        """    void build_w4(int cards, const std::vector<int>& readers) {
        build(cards, int(readers.size()));
        std::vector<std::vector<MoveRow>> banks(readers.size());
        std::vector<bool> is_reader(cards, false);
        for (int site : readers) is_reader[site] = true;
        universe = 0;
        for_each_w4_move(cards, [&](const auto& row, const auto& inverse) {
            ++universe;
            std::array<int, 4> sites{};
            int count = 0;
            for (int r = 0; r < cards; ++r)
                if (row[r] != r) sites[count++] = r;
            unsigned code = 0;
            for (int i = 0; i < count; ++i) code |= unsigned(sites[i]) << (7*i);
            for (unsigned kind = 0; kind < 13; ++kind) {
                MoveRow packed{code | (kind << 28)};
                if (packed.size() != count) continue;
                bool same = true;
                for (int i = 0; i < count; ++i)
                    same &= packed[sites[i]] == row[sites[i]];
                if (!same) continue;
                for (size_t x = 1; x < readers.size(); ++x) {
                    const int old = (readers[x] + cards - 1) % cards;
                    if (!is_reader[inverse[old]]) banks[x].push_back(packed);
                }
                return;
            }
            throw std::runtime_error("missing W4 row representation");
        });
        for (size_t x = 1; x < readers.size(); ++x) restrict_bank(int(x), std::move(banks[x]));
    }

    void restrict_bank(int x,""")
    hpath, cpp = WORK / "w4c1471_root_moves.h", WORK / "root_w4.cpp"
    hpath.write_text(header)
    source = replace_once((WORK / "root_legacy.cpp").read_text(),
                          '#include "mb1405_moves.h"', '#include "w4c1471_root_moves.h"')
    cpp.write_text(replace_once(source, "  moves.build(n,a);",
                                '''  if(!root_only||bankpath!="-")throw runtime_error("W4 root only");
  moves.build_w4(n,readers);'''))
    obj = cpp.with_suffix(".o")
    build = solo(Job("compile_w4", 90, lambda _: [
        "clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts",
        "-c", cpp, "-o", obj,
    ]))
    link = solo(Job("link_w4", 30, lambda _: ["clang++", obj, "-o", ROOT_EXE]))
    assert build["returncode"] == link["returncode"] == 0
    return dict(source=pin(cpp), header=pin(hpath), binary=pin(ROOT_EXE), compile=build, link=link)


def root_job(label, case, cap=90):
    lengths = [next((i for i, x in enumerate(crib) if x is None), len(crib)) for crib in case.crib]
    known = [row[:length] for row, length in zip(case.crib, lengths, strict=True)]
    prefix = replace(case, crib=known,
                     ciphertext=[row[:length] for row, length in zip(case.ciphertext, lengths, strict=True)])
    packet, layout = (WORK / "inputs" / f"{label}.{ext}" for ext in ("root.txt", "readers.txt"))
    native_input(prefix, packet, cap - 2)
    layout.write_text(" ".join(map(str, case.readers)) + "\n")
    return Job(f"root_{label}", cap, lambda _: [ROOT_EXE, packet, root_path(label), "root", layout])


def check_root(label, case, truth=None):
    result = read(root_path(label))
    assert result["status"] in ("ROOT_COMPLETE", "UNSAT")
    if result["status"] == "UNSAT":
        assert truth is None
        return
    details = read(str(root_path(label)) + ".root.json")
    assert details["complete"] and details["consistent"] and details["universal_rows"] == 221474
    if truth is None:
        return
    n = case.n
    domains = result["root_domains"]
    pulls = [[(site + 1) % n for site in row] for row in truth["T"]]
    states = {(): truth["q"]}
    for crib in case.crib:
        known = next((i for i, x in enumerate(crib) if x is None), len(crib))
        path = ()
        for x in crib[:known - 1]:
            edge = (*path, x)
            states.setdefault(edge, [states[path][site] for site in pulls[x]])
            path = edge
    assert len(domains) == n * (len(pulls) + len(states))
    for mask, glyph in zip(domains, (g for row in (*pulls, *states.values()) for g in row), strict=True):
        assert mask & (1 << glyph)
