"""Build owned copies of the frozen root adapter and pre-exec guard."""
import subprocess

from w83_1758_runtime import ASSETS, ROOT, free_disk, pin

SCRIPTS = ROOT / "scripts"

FILTER = """ bool legalfilter(int p){
  // Row variables store advanced source slots. Once the support budget is
  // forced, every position outside it must take its cyclic baseline.
  int used=0;
  for(int r=0;r<n;++r)used+=!(d[ix(p,r)]&(Mask(1)<<((r+1)%n)));
  if(used>support)return false;
  if(used==support)for(int r=0;r<n;++r){
   Mask base=Mask(1)<<((r+1)%n);
   if((d[ix(p,r)]&base)&&!reduce(ix(p,r),base))return false;
  }
  return true;
 }
"""


def replace_once(code, old, new):
    assert code.count(old) == 1, old
    return code.replace(old, new)


def native_source():
    code = (SCRIPTS / "mb1405_decode.cpp").read_text()
    start, end = code.index(" bool legalfilter("), code.index(" void leaf(")
    code = code[:start] + FILTER + code[end:]
    start, end = code.index("  moves.build(n,a);"), code.index("\n }\n};", code.index("  moves.build(n,a);"))
    code = code[:start] + '  if(!root_only||bankpath!="-")throw runtime_error("width build supports the root adapter only");' + code[end:]
    for old, new in (
        ("for(int p=0;p<a+1;++p)for(int r=0;r<n;++r)", "for(int p=0;p<a+states;++p)for(int r=0;r<n;++r)"),
        ("readers[x]=(n==83&&a==27)?3*x:n*x/a;", "readers[x]=n*x/a;"),
        ("int main(int argc,char**argv)", 'extern "C" int ch1704_root(int argc,char**argv)'),
        ("support!=4", "(support!=4&&support!=6&&support!=8)"),
        ("if(p<a)return legalfilter(p);", "if(p<a&&!legalfilter(p))return false;"),
        ("  for(int x=0;x<a;++x)pass.counts.push_back(moves.count(x));\n", ""),
        ("    for(int x=0;x<a;++x)moves.sync(x,&d[ix(x,0)],true);\n", ""),
        ("   for(int x=0;x<a;++x)moves.sync(x,&d[ix(x,0)],true);\n", ""),
    ):
        code = replace_once(code, old, new)
    for first, last in (("::lp.resize(", 'throw runtime_error("bad LM");'),
                        ("slp.resize(sz);", 'throw runtime_error("bad S model");')):
        start, end = code.index(first), code.index(last) + len(last)
        code = code[:start] + "if(!root_only){" + code[start:end] + "}" + code[end:]
    return code


def build():
    root = ASSETS / "root.cpp"
    root.write_text(native_source())
    footprint = ASSETS / "footprint.c"
    footprint.write_text(replace_once((SCRIPTS / "sh1723_footprint.c").read_text(),
                                      "seconds <= 1500", "seconds <= 1800"))
    steps = [
        ["clang", "-O2", str(footprint), "-o", str(ASSETS / "footprint")],
        ["clang", "-O2", "-DSH1723_LIBRARY", "-dynamiclib", str(footprint),
         "-o", str(ASSETS / "footprint.dylib")],
        ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-dynamiclib",
         "-I", str(SCRIPTS), str(root), "-o", str(ASSETS / "root.dylib")],
        ["clang++", "-O3", "-std=c++17", "-dynamiclib", str(SCRIPTS / "w83_1758_rank.cpp"),
         "-o", str(ASSETS / "rank.dylib")],
    ]
    for command in steps:
        free_disk()
        subprocess.run(command, check=True)
    return dict(commands=steps, products=[pin(ASSETS / x) for x in
                ("footprint", "footprint.dylib", "root.dylib", "rank.dylib")])
