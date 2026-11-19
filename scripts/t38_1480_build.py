"""Build an observing copy of the pinned arm A for synthetic puzzle tracing."""
from pathlib import Path

from t38_1480_run import ROOT, WORK, job, children, clean, pin


def replace(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected exactly one anchor: {old}")
    return source.replace(old, new)


def instrument(source):
    source = replace(source, " FrontierTrace observer;", """ FrontierTrace observer;
 ofstream positions;
 bool snapshot_frontier=false;""")
    source = replace(source, "  Frontier frontier;", """  Frontier frontier;
  TraceQueueSnapshot snapshot{frontier, out, snapshot_frontier};""")
    source = replace(source, " struct BeamLess{", """ template<class Queue> struct QueueDigest {
  static void save(const Queue& queue, const string& out){
   CC_SHA256_CTX ctx;
   CC_SHA256_Init(&ctx);
   for(const auto& state:queue){
    auto feed=[&](const auto& v){CC_SHA256_Update(&ctx,&v,sizeof(v));};
    feed(state->serial);feed(state->depth);feed(state->decided);feed(state->priority);
    feed(state->subtree);feed(state->truth);
    CC_SHA256_Update(&ctx,state->domains.data(),CC_LONG(state->domains.size()*sizeof(Mask)));
   }
   unsigned char digest[CC_SHA256_DIGEST_LENGTH];
   CC_SHA256_Final(digest,&ctx);
   ofstream file(out+".frontier.txt");
   file<<queue.size()<<" ";
   for(unsigned char b:digest)file<<hex<<setfill('0')<<setw(2)<<unsigned(b);
   file<<'\\n';
  }
 };
 template<class Queue> struct TraceQueueSnapshot {
  const Queue& queue;
  const string& path;
  bool enabled;
  ~TraceQueueSnapshot(){if(enabled)QueueDigest<Queue>::save(queue,path);}
 };
 template<class Queue> TraceQueueSnapshot(const Queue&, const string&, bool)->TraceQueueSnapshot<Queue>;
 struct BeamLess{""")
    source = replace(source, "   event.serial=st->serial;event.decided",
                     """   if(positions.is_open()){
    positions<<st->serial;
    for(const auto& body:p.text)positions<<' '<<body.size();
    positions<<'\\n';
   }
   event.serial=st->serial;event.decided""")
    return replace(source, '}else if(arg=="--decision-trace")', '''}else if(arg=="--trace-frontier")s.snapshot_frontier=true;
 else if(arg=="--trace-positions"){
  s.positions.open(s.out+".positions.txt");
  if(!s.positions)return 3;
 }else if(arg=="--decision-trace")''')


def compile_copy(label, source, options=()):
    directory = WORK / "build"
    directory.mkdir(exist_ok=True)
    cpp, executable = (directory / f"{label}{suffix}" for suffix in (".cpp", ""))
    cpp.write_text(source)
    report, = children(job(directory / f"{label}_compile", 85, [
        "/usr/bin/clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
        "-I", ROOT / "scripts", *options, cpp, "-o", executable]))
    if report["returncode"]:
        print((directory / f"{label}_compile/log").read_text(), flush=True)
    clean(report)
    return dict(binary=pin(executable), source=pin(cpp), child=report)


def oracle(source):
    """Keep the puzzle search unchanged apart from the named synthetic givens."""
    source = replace(source, " string reader_path;", " string reader_path, oracle_types_path;")
    source = replace(source, "  sparse_rows=sparse_catalogue(catalogue,n);", """  if(!oracle_types_path.empty()){
   ifstream types(oracle_types_path);
   for(auto& menu:catalogue){
    int count=-1;
    if(!(types>>count)||(count!=0&&count!=3&&count!=4))throw runtime_error("bad oracle row type");
    menu.erase(remove_if(menu.begin(),menu.end(),[&](const auto& row){
     int moved=0;
     for(int r=0;r<n;++r)moved+=row[r]!=r;
     return moved!=count;
    }),menu.end());
    if(menu.empty())throw runtime_error("empty oracle row type");
   }
   string extra;
   if(types>>extra)throw runtime_error("trailing oracle row types");
  }
  sparse_rows=sparse_catalogue(catalogue,n);""")
    source = replace(source, "  while(!frontier.empty()){", """  while(!frontier.empty()){
   if(!oracle_types_path.empty()&&certificates){status="ORACLE_CERTIFICATE";return;}""")
    source = replace(source, '  exhaustive=beam_pruned==0;status=exhaustive?',
                     '''  if(!oracle_types_path.empty()&&certificates){status="ORACLE_CERTIFICATE";return;}
  exhaustive=beam_pruned==0;status=exhaustive?''')
    return replace(source, '}else if(arg=="--decision-trace")',
                   '}else if(arg=="--oracle-types"&&j+1<argc)s.oracle_types_path=argv[++j];'
                   'else if(arg=="--decision-trace")')
