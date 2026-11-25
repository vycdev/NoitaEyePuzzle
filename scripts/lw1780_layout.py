"""Explicit reader sites for the frozen W4 practice solver."""
from contextlib import contextmanager
import subprocess
from unittest.mock import patch

from ft1578_runtime import ROOT, pin
from s83_1739_work import replace as adapt_function
from w83_1758_build import native_source, replace_once

WORK = ROOT / "generated/layoutw4_1780"
OUT = ROOT / "results/layoutw4_1780_20261125"
ASSETS = WORK / "assets"
ROOT_LIBRARY = ASSETS / "w4-root.dylib"
FLOOR = [83 * x // 27 for x in range(27)]


def validate_sites(n, a, sites):
    assert len(sites) == a and len(set(sites)) == a, sites
    assert all(type(site) is int and 0 <= site < n for site in sites), sites
    sites = set(sites)
    assert all((site + 1) % n not in sites for site in sites), sites


def check_packet(packet, cards=None):
    from nj1606_common import LENGTHS

    n, a, sites = (packet[field] for field in ("n", "a", "sites"))
    assert a == 27 and n == 83 and (cards is None or cards == n)
    validate_sites(n, a, sites)
    for field in ("ciphertext", "crib"):
        assert tuple(map(len, packet[field])) == LENGTHS, field
    for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
        assert all(type(g) is int and 0 <= g < n for g in cipher)
        assert all(x is None or type(x) is int and 0 <= x < a for x in crib)


def install():
    """Bind the packet's single ordered letter-to-site map in every phase."""
    import nj1606_common
    import ss1686_moves
    import wt1694_solver

    nj1606_common.check_packet = ss1686_moves.check_packet = check_packet
    wt1694_solver.adapt = adapt_function(wt1694_solver.adapt, (
        ("assert case.readers == [case.n * x // case.a for x in range(case.a)]",
         "validate_sites(case.n, case.a, case.readers)"),
    ))
    wt1694_solver.adapt.__globals__["validate_sites"] = validate_sites


def build_root():
    """Change the native root wire format, with the same propagation code."""
    source = replace_once(native_source(), "readers.resize(a);for(int x=0;x<a;++x)readers[x]=n*x/a;", """
  if(a<1||a>n)throw runtime_error("invalid reader count");
  readers.resize(a);
  vector<bool> occupied(n,false);
  for(int& site:readers){
   if(!(in>>site)||site<0||site>=n||occupied[site])
    throw runtime_error("invalid explicit reader site");
   occupied[site]=true;
  }
  for(int site:readers)if(occupied[(site+1)%n])
   throw runtime_error("reader sites touch in cyclic order");""")
    path = ASSETS / "lw1780_root.cpp"
    path.write_text(source)
    args = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-dynamiclib",
            "-I", str(ROOT / "scripts"), str(path), "-o", str(ROOT_LIBRARY)]
    subprocess.run(args, check=True, timeout=120)
    return dict(source=pin(path), library=pin(ROOT_LIBRARY), command=args)


def native_request(width, case, destination, cap):
    from w83_1758_worker import native_request as frozen

    validate_sites(case.n, case.a, case.readers)
    frozen(width, case, destination, cap)
    lines = destination.read_text().splitlines(keepends=True)
    lines.insert(case.a + 2, " ".join(map(str, case.readers)) + "\n")
    destination.write_text("".join(lines))


@contextmanager
def exact_layout():
    from hw1772_worker import wide_repair
    import ch1704_native

    with wide_repair(), patch.object(
        ch1704_native, "prefix_packet", lambda case, path, cap: native_request(4, case, path, cap)
    ):
        yield


def physical(packet, key, *, frozen_law=True):
    """Check actual moves in both directions, with the specified row predicate."""
    import nj1606_common
    from w83_1758_common import legal_row

    def legal(row, letter, readers, _law, n):
        if frozen_law:
            return legal_row(row, letter, readers, n, 4)
        return (len(row) == n and sorted(row) == list(range(n)) and
                sum(i != old for i, old in enumerate(row)) <= (4 if letter else 0))

    with patch.multiple(nj1606_common, check_packet=check_packet, legal=legal):
        return nj1606_common.replay(packet, key, "W4")


def audit(packet, key, root):
    """Check every root mask against the supplied physical practice key."""
    from ch1704_inputs import audit_domains
    from cl1466_engine import load_case

    return audit_domains(load_case(packet), root, key)
