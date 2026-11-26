"""Build widened copies of the exact Noita puzzle window matchers."""
import ctypes as c
from io import StringIO
from pathlib import Path
import subprocess

import s41865_run as fixed
from fm1863_shapes import MENUS


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def build(work):
    original = fixed.CPP.read_text()
    enlarged = replace_once(original, "max_width = 12", "max_width = 24")
    source = work / "sl1866_fixed.cpp"
    source.write_text(enlarged)
    compile_library(source, work / "sl1866_fixed.dylib")
    # A bank census needs full support sets. The usual existential matcher
    # can strip singleton endpoints, but that shortcut can change the bank.
    support = work / "sl1866_support.cpp"
    support.write_text(replace_once(
        enlarged, "int classes = strip_singleton_ends(0, width);",
        """int classes = 0;
        if (witnesses == nullptr) classes = strip_singleton_ends(0, width);
        else {
            length = width;
            classes = 1 + *std::max_element(pattern, pattern + width);
        }"""))
    compile_library(support, work / "sl1866_support.dylib")

    inherited = Path(__file__).with_name("fm1863_exact.cpp").read_text()
    # Use only the single-pattern matcher. Its old all-pattern enumerator
    # packs labels in four bits and cannot represent these widths.
    menu = inherited[:inherited.index("struct Census {")]
    menu = replace_once(menu, "#include <stdexcept>", "#include <stdexcept>\n#include <sstream>")
    menu = replace_once(menu, "max_length = 12", "max_length = 24")
    menu = replace_once(menu, "uint64_t nodes = 0;",
                        "uint64_t nodes = 0, cap = 0;\n    bool capped = false;")
    menu = replace_once(menu, "        ++nodes;",
                        "        if (++nodes > cap) { capped = true; return false; }")
    menu = replace_once(menu, "if (blocked[r]) return false;",
                        "if (capped || blocked[r]) return false;")
    menu = replace_once(menu, '#include "fm1863_front.hpp"',
                        "int Exact::front_status() { return 0; }")
    source = work / "sl1866_menu.cpp"
    source.write_text(menu + """
}  // namespace

extern "C" {
Exact* sl_menu_new(int cards, int bank, int rotation, int detached, int sticky,
                   const char* rows) {
    std::istringstream input(rows);
    return new Exact(cards, bank, rotation, detached, sticky, false, input);
}
void sl_menu_free(Exact* model) { delete model; }
int sl_menu_check(Exact* model, const uint8_t* word, int length, bool identity,
                  uint64_t cap, uint64_t* work) {
    model->length = length;
    model->nodes = 0;
    model->cap = cap;
    model->capped = false;
    std::copy_n(word, length, model->pattern.begin());
    bool result = model->possible(identity);
    *work = model->nodes;
    return model->capped ? -1 : result;
}
}
""")
    compile_library(source, work / "sl1866_menu.dylib")


def compile_library(source, target):
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", str(source), "-o", str(target)], check=True, timeout=45)


def libraries(work):
    fixed.LIBRARY = work / "sl1866_fixed.dylib"
    native = fixed.library()
    fixed.LIBRARY = work / "sl1866_support.dylib"
    support = fixed.library()
    menu = c.CDLL(str(work / "sl1866_menu.dylib"))
    menu.sl_menu_new.restype = c.c_void_p
    menu.sl_menu_new.argtypes = [c.c_int] * 5 + [c.c_char_p]
    menu.sl_menu_free.restype = None
    menu.sl_menu_free.argtypes = [c.c_void_p]
    menu.sl_menu_check.restype = c.c_int
    menu.sl_menu_check.argtypes = [
        c.c_void_p, fixed.WORD, c.c_int, c.c_bool, c.c_uint64, fixed.P64,
    ]
    return native, support, menu


class MenuMatcher(fixed.Matcher):
    def __init__(self, native, name, n=fixed.DECK, k=fixed.BANK):
        menu = MENUS[name]
        rows = StringIO()
        rows.write(str(len(menu.shapes)))
        for reader in range(n):
            for index in range(len(menu.shapes)):
                pull = menu.pull(reader, n, index)
                push = [0] * n
                for dst, src in enumerate(pull):
                    push[(src + 1) % n] = dst
                rows.write("\n" + " ".join(map(str, push)))
        self.native = native
        self.model = native.sl_menu_new(n, k, menu.rotational, menu.detached, menu.sticky,
                                        rows.getvalue().encode())
        self.identity = menu.identity
        self.cache = {}
        self.minimal = {}
        self.work = self.calls = 0

    def __exit__(self, *_):
        self.native.sl_menu_free(self.model)

    def raw(self, word, cap):
        used = c.c_uint64()
        grade = self.native.sl_menu_check(self.model, fixed.u8(word), len(word), self.identity,
                                          cap, c.byref(used))
        self.work += used.value
        self.calls += 1
        return grade
