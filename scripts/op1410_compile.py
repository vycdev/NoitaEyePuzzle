"""Apply the open-row overlay to task-local copies of the portfolio beams."""

from op1410_common import G, ROOT, checkpoint, pin, run

BEAM_SOURCES = {"original": "fb1385_refill.cpp", "wider": "bf1396_refill.cpp"}


def replace_once(text, source, target):
    if text.count(source) != 1:
        raise ValueError(f"Expected one frozen source anchor: {source}")
    return text.replace(source, target, 1)


def overlay(source):
    text = "#include <array>\n" + source.read_text()
    text = replace_once(text, "struct Solver{", 'struct Solver{\n#include "op1410_open.inc"')
    text = replace_once(text, " bool legalfilter(int p){",
                        " bool legalfilter(int p){\n  if(open_letters)return sparse_filter(p);")
    text = replace_once(text, "if(in>>bankpath)allowlist(bankpath);",
                        "if(in>>bankpath)allowlist(bankpath);if(open_letters)index_rows();")
    text = replace_once(text, "o<<'{';ng_output(o);", "o<<'{';ng_output(o);open_stats(o);")
    text = replace_once(text, 'if(arg=="--nogood")',
                        'if(arg=="--open-mask"){s.open_letters=stoul(argv[++i]);}'
                        'if(arg=="--bridge-bank"){s.bridge_bank=argv[++i];}'
                        'if(arg=="--nogood")')
    start = text.index(" int prefix_choice(){")
    end = text.index(" // A frozen1370 branch", start)
    section = replace_once(text[start:end], "if(p<a&&!freq[p])continue;",
                           "if(p<a&&(!freq[p]||row_is_open(p)))continue;")
    text = text[:start] + section + text[end:]
    start = text.index(" void best_first(){")
    end = text.index(" bool probe_mode=", start)
    section = replace_once(text[start:end], "int bv=prefix_choice();",
                           "int bv=prefix_choice();\n   if(bv<0)bv=next_open_crib_cell();")
    marker = "int bp=bv/(2*n),br=bv%n;bool inverse=(bv%(2*n))>=n;Mask opts=d[bv];"
    section = replace_once(section, marker,
                           "if(branch_open(bv/(2*n),enqueue,depth,st->serial))continue;\n   " + marker)
    return text[:start] + section + text[end:]


def compile_beams():
    outputs = {}
    for beam, name in BEAM_SOURCES.items():
        copy = G / f"op1410_{beam}.cpp"
        copy.write_text(overlay(ROOT / "scripts" / name))
        binary = G / f"op1410_{beam}"
        run(["clang++", "-std=c++17", "-O3", "-DNDEBUG", "-I", ROOT / "scripts",
             copy, "-o", binary], "compile_" + beam, 120)
        outputs[beam] = dict(binary=pin(binary), generated_source=pin(copy))
    checkpoint("BINARIES", beams=outputs)
    return outputs


if __name__ == "__main__":
    compile_beams()
