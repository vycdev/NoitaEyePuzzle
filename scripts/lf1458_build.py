"""Build a root adapter for frozen PROP and a reader-input adapter for fg1412."""
from pathlib import Path

from lf1458_common import LANE3, OUT, RDPINS, ROOT, WORK, checkpoint, load, pin, succeeded
from lf1458_pins import copy

VOTE = ROOT / "results/readvote_1454_20261119/PROTOCOL.json"
SAT = ROOT / "results/readsat_1455_20261119/PROTOCOL.json"
ROOT_EXPORT = ROOT / "results/satmove83_1408_20261118/STAGE1.json"
BASE = WORK / "source"
PROP = WORK / "prop"
REFILL = WORK / "refill_layout"


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def prop_adapter(source):
    # Bind every reader through PROP's ordinary assignment before its first
    # fixed-point pass. Emit the same forward-mask order as the clause exporter.
    source = replace_once(source, "if(variable_readers())ok=put_reader(0,0)&&reader_constraints()&&ok;",
                          """if(variable_readers()){
   ok=put_reader(0,0)&&ok;
   if(!reader_path.empty()) {
    ok=(readers[0]==0)&&ok;
    for(int x=1;x<a;++x)ok=put_reader(x,readers[x])&&ok;
   }
   ok=reader_constraints()&&ok;
  }""")
    source = replace_once(source, "  int blocksize=0;in>>blocksize;", """  if(rv_root_only&&!reader_path.empty()){
   if(!in)throw runtime_error("bad layout prefix input");
   for(int r=0;r<n;++r)baseline_mask[r]=Mask(1)<<((r+1)%n);
   try {
    rootok=ok&&propagate_readers();
    status=rootok?"ROOT_COMPLETE":"UNSAT";
   } catch(const Stop&) {status="CAPPED";}
   ofstream result(out);
   result<<"{\\"status\\":\\""<<status<<"\\",\\"seconds\\":"<<elapsed()
         <<",\\"operations\\":"<<propops<<",\\"root_domains\\":[";
   if(rootok)for(int p=0;p<a+states;++p)for(int r=0;r<n;++r){
    if(p||r)result<<',';
    result<<d[ix(p,r)];
   }
   result<<"]}\\n";result.close();exit(0);
  }
  int blocksize=0;in>>blocksize;""")
    return source


def refill_adapter(source):
    source = replace_once(source, " vector<int> readers;", " vector<int> readers;\n string reader_path;")
    source = replace_once(source, "readers.resize(a);for(int x=0;x<a;++x)readers[x]=n*x/a;makecatalogue();",
                          """readers.resize(a);for(int x=0;x<a;++x)readers[x]=n*x/a;
  if(!reader_path.empty()){
   ifstream layout(reader_path);
   set<int> sites;
   for(int& site:readers){
    if(!(layout>>site)||site<0||site>=n||!sites.insert(site).second)
     throw runtime_error("invalid supplied reader layout");
   }
   string extra;
   if(readers[0]!=0||sites.count(n-1)||(layout>>extra))
    throw runtime_error("supplied layout conflicts with normalized row zero");
  }
  makecatalogue();""")
    source = replace_once(source, "if(rowcomplete||retainall){ofstream all",
                          "if(rowcomplete||retainall||!reader_path.empty()){ofstream all")
    return replace_once(source, 'else if(arg=="--retain-all")s.retainall=true;else return 2;',
                        'else if(arg=="--retain-all")s.retainall=true;'
                        'else if(arg=="--reader-layout"&&j+1<argc)s.reader_path=argv[++j];else return 2;')


def compile_adapter(binary, adapter, original):
    source = BASE / (binary.name + ".cpp")
    source.write_text(adapter((BASE / original).read_text()))
    timing = succeeded(["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                        "-I", ROOT / "scripts", source, "-o", binary],
                       WORK / ("build_" + binary.name), 120)
    return dict(source=pin(source), binary=pin(binary), child=timing)


def build():
    BASE.mkdir(exist_ok=True)
    vote = load(VOTE)
    history = load(RDPINS)
    prop_spec = next(p for p in vote["pins"] if p["path"] == "generated/rv1454/readvote.cpp")
    fast_spec = next(p for p in history["origin"] if p["path"].endswith("/fast.cpp"))
    headers = ("mc1383_eval.h", "nc1393_fast.h", "rv1454_readers.h", "rd1452_catalogue.h")
    originals = [
        copy(LANE3 / prop_spec["path"], BASE / "readvote.cpp", prop_spec),
        copy(ROOT / "generated/nc1393/fast.cpp", BASE / "fast.cpp", fast_spec),
    ]
    from lf1458_common import verify_pin
    for name in headers:
        candidates = [p for p in (*history["origin"], *vote["pins"]) if p["path"].endswith("/"+name)]
        if name == "rd1452_catalogue.h" and not candidates:
            candidates = [p for p in load(RDPINS.with_name("PROTOCOL.json"))["pins"]
                          if p["path"] == f"scripts/{name}"]
        originals.append(verify_pin(candidates[0], ROOT / "scripts" / name))

    clause = load(SAT)
    installed = [verify_pin(p, ROOT / "scripts" / Path(p["path"]).name) for p in clause["sources"]
                 if Path(p["path"]).name == "rs1455_solve.py"]
    assert len(installed) == 1
    from lf1458_common import RSPINS
    for spec in load(RSPINS)["sources"]:
        name = Path(spec["path"]).name
        installed.append(verify_pin(spec, ROOT / "generated/rs1455/stock" / name))
        installed.append(verify_pin(spec, ROOT / "scripts" / name))

    runs = [compile_adapter(binary, adapter, original)
            for binary, adapter, original in ((PROP, prop_adapter, "readvote.cpp"),
                                              (REFILL, refill_adapter, "fast.cpp"))]
    return dict(originals=originals, clause=installed, builds=runs)
