"""Build a task-local copy of the PySAT 1.9.dev17 CaDiCaL300 backend."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import sys
import sysconfig
import tarfile
from urllib.request import urlopen

from so1519_base import ROOT, WORK, child, headroom, pin, setup, write

URL = ("https://files.pythonhosted.org/packages/d8/90/"
       "dfe512facf5def6efd483c05506495860d5fffb33573f09b419fd1f8d5b8/"
       "python_sat-1.9.dev17.tar.gz")
SHA256 = "826e9ef8a8086f5139c05eb89aaa05ebfa72f8a622cd7be429d10a2b1cbb1955"
NATIVE = WORK / "native"
MODULE = NATIVE / ("pysolvers" + sysconfig.get_config_var("EXT_SUFFIX"))


def build():
    source_dir = NATIVE / "cadical300"
    jobs = NATIVE / "build_jobs"
    source_dir.mkdir(exist_ok=False)
    headroom(600)
    archive = WORK / "python-sat.tar.gz"
    if not archive.exists():
        with urlopen(URL, timeout=25) as stream:
            archive.write_bytes(stream.read(8 << 20))
    assert sha256(archive.read_bytes()).hexdigest() == SHA256
    with tarfile.open(archive) as bundle:
        prefix = "python_sat-1.9.dev17/solvers/"
        module_cc = NATIVE / "pysolvers.cc"
        module_cc.write_bytes(bundle.extractfile(prefix + "pysolvers.cc").read())
        patch = NATIVE / "cadical300.patch"
        patch.write_bytes(bundle.extractfile(prefix + "patches/cadical300.patch").read())
        with tarfile.open(fileobj=BytesIO(bundle.extractfile(prefix + "cadical300.tar.gz").read())) as native:
            for member in native.getmembers():
                parts = Path(member.name).parts
                selected = parts[1:] == ("scripts", "make-build-header.sh")
                if member.isfile() and len(parts) == 3 and (parts[1] == "src" or selected):
                    name = "file0.cpp" if parts[2] == "file.cpp" else parts[2]
                    (source_dir / name).write_bytes(native.extractfile(member).read())
    receipts = []

    def run(label, argv, cwd=ROOT):
        record = child(jobs / label, 45, lambda _: argv, cwd=cwd)
        receipts.append(record)
        if record["returncode"] or record["watchdog"]:
            raise RuntimeError(f"{label} failed: {(jobs / label / 'log').read_text()[-4000:]}")

    run("patch", ["patch", "-f", "-s", "-p2", "-i", patch], cwd=source_dir)
    # testing.hpp is upstream's accessor for the private native solver pointer.
    testing = source_dir / "testing.hpp"
    testing.write_text(testing.read_text().replace("CaDiCaL {", "CaDiCaL300 {"))
    original = source_dir / "decide.cpp"
    source = original.read_text()
    marker = "int idx = next_decision_variable ();"
    assert source.count(marker) == 1
    source = source.replace(marker, marker + "\n        idx = ordered_hidden_decision (*this, idx);")
    original.write_text(source.replace('#include "internal.hpp"',
                                       '#include "internal.hpp"\n#include "so1519_native.hpp"'))
    flags = ["-O3", "-DNDEBUG", "-DQUIET", "-DNCLOSEFROM", "-DNBUILD", "-fPIC"]
    cxx = ["clang++", "-std=c++11", "-fno-strict-aliasing", "-Wno-deprecated", *flags]
    names = re.search(r"^SOURCES\s*:= (.+)$", (source_dir / "Makefile").read_text(), re.M)[1].split()
    paths = [source_dir / name for name in names] + [ROOT / "scripts/so1519_native.cpp"]
    objects = []
    for path in paths:
        obj = NATIVE / (path.stem + ".o")
        run(path.stem, cxx + ["-I", source_dir, "-I", ROOT / "scripts", "-c", path, "-o", obj])
        objects.append(obj)
    kitten = NATIVE / "kitten.o"
    run("kitten", ["clang", *flags, "-c", source_dir / "kitten.c", "-o", kitten])
    module_obj = NATIVE / "pysolvers.o"
    run("binding", ["clang++", "-std=c++11", "-O3", "-DNDEBUG", "-DWITH_CADICAL300",
                    "-I", NATIVE, "-I", sysconfig.get_path("include"), "-c", module_cc, "-o", module_obj])
    run("link", ["clang++", "-bundle", "-undefined", "dynamic_lookup", *objects, kitten, module_obj,
                 "-o", MODULE])
    write(NATIVE / "build.json", dict(module=pin(MODULE), public_source=pin(archive), url=URL,
                                     jobs=len(receipts), all_reaped=all(row["reaped"] for row in receipts),
                                     child_awake_seconds=round(sum(row["awake_seconds"] for row in receipts), 3),
                                     peak_rss_bytes=max(row["peak_rss_bytes"] for row in receipts),
                                     minimum_free_bytes=min(row["free_bytes_before"] for row in receipts)))


if __name__ == "__main__":
    setup()
    build()
