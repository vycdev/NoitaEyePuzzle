"""Relink the pinned 1519 CaDiCaL build with observation-only trace hooks."""
from pathlib import Path
import shutil
import sysconfig

from mt1529_common import LANE3, SCRIPTS, WORK, batch, job, pin, read, setup, verify, checkpoint

OLD = LANE3 / "generated/so1519/native"
NATIVE = WORK / "native"


def build():
    upstream = read(OLD / "build.json")
    verify(dict(upstream["module"], path=str(OLD / Path(upstream["module"]["path"]).name)))
    NATIVE.mkdir(exist_ok=True)
    original = OLD / "cadical300"
    hooks = {
        "propagate": ("inline void Internal::search_assign (int lit, Clause *reason) {",
                      "  mt1529_assign (*this, lit, reason == decision_reason);",
                      "void mt1529_assign(Internal &, int, bool);"),
        "analyze": ("void Internal::analyze () {", "  mt1529_conflict (*this);",
                    "void mt1529_conflict(Internal &);"),
    }
    arguments = ["clang++", "-std=c++11", "-fno-strict-aliasing", "-Wno-deprecated", "-O3",
                 "-DNDEBUG", "-DQUIET", "-DNCLOSEFROM", "-DNBUILD", "-fPIC", "-I", original]
    tasks = []
    for name, (marker, hook, declaration) in hooks.items():
        source = (original / (name + ".cpp")).read_text()
        assert source.count(marker) == 1
        include = '#include "internal.hpp"'
        source = source.replace(include, include + "\nnamespace CaDiCaL300 { " + declaration + " }", 1)
        target = NATIVE / (name + ".cpp")
        target.write_text(source.replace(marker, marker + "\n" + hook))
        tasks.append((name, target))
    tasks.append(("mt1529_trace", SCRIPTS / "mt1529_trace.cpp"))
    timing = batch(job(f"native-{name}", 60, lambda _, name=name, path=path:
                       [*arguments, "-c", path, "-o", NATIVE / (name + ".o")])
                   for name, path in tasks)
    assert all(row["reaped"] and not row["watchdog"] for row in timing.values()), timing
    objects = sorted(path for path in OLD.glob("*.o") if path.stem not in hooks)
    patched = [NATIVE / (name + ".o") for name, _ in tasks]
    target = NATIVE / ("pysolvers" + sysconfig.get_config_var("EXT_SUFFIX"))
    timing.update(batch([job("native-link", 60, lambda _:
                             ["clang++", "-bundle", "-undefined", "dynamic_lookup",
                              *objects, *patched, "-o", target])]))
    assert target.is_file()
    checkpoint("TRACE_BUILD", status="PASS", baseline=upstream["module"], source=upstream["public_source"],
               module=pin(target), relinked_objects=len(objects), jobs=len(timing))


if __name__ == "__main__":
    setup()
    build()
