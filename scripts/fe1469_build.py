"""Build both frontier arms from the pinned step-1467 observer source."""
from fs1467_build import compile_cpp

from fe1469_run import BASE, WORK, pin


def modify(source):
    def edit(before, after):
        nonlocal source
        if source.count(before) != 1:
            raise ValueError(f"Expected a unique frontier anchor: {before}")
        source = source.replace(before, after)

    edit("#include <set>", "#include <set>\n#include <map>")
    edit(" FrontierTrace observer;", """ FrontierTrace observer;
 bool entry_certification=false, shallow_share=false;
 ofstream entry_log;
 uint64_t shallow_expansions=0;
""".rstrip())
    edit(" vector<int> canonical(){", " vector<int> canonical(bool complete_names=false){")
    edit("""  // Name cells are fixed by the unchanged prefix MRV before tracing.
  for(int r=0;r<n;++r){if(pc(d[ix(a,r)])!=1)throw runtime_error("unfixed canonical name");flat.push_back(bit(d[ix(a,r)]));}""",
         """  // The original expansion path fixes all names before completion.
  // At entry, unread card names may still have domains. A perfect matching
  // extends the fixed names that the complete deterministic read used.
  const Mask* names=d.data()+ix(a,0);
  if(complete_names&&any_of(names,names+n,[](Mask m){return pc(m)!=1;})){
   MatchingSupport matching(names,n);
   if(!matching.solve())throw runtime_error("no canonical name matching");
   flat.insert(flat.end(),matching.matched_row.begin(),matching.matched_row.begin()+n);
  }else{
   for(int r=0;r<n;++r){
    if(pc(names[r])!=1)throw runtime_error("unfixed canonical name");
    flat.push_back(bit(names[r]));
   }
  }""")

    edit("  multiset<shared_ptr<BeamState>,BeamLess> frontier;", """  using Frontier=multiset<shared_ptr<BeamState>,BeamLess>;
  Frontier frontier;
  auto by_priority=[](const Frontier::iterator& x,const Frontier::iterator& y){return BeamLess{}(*x,*y);};
  using DepthQueue=set<Frontier::iterator,decltype(by_priority)>;
  map<int,DepthQueue> by_depth;
  auto discard=[&](Frontier::iterator it){
   if(shallow_share){
    auto depth=by_depth.find((*it)->depth);
    depth->second.erase(it);
    if(depth->second.empty())by_depth.erase(depth);
   }
   frontier.erase(it);
  };""")
    edit("   scored_enqueues+=p.decided>0;", """   if(entry_certification&&p.need<0&&p.decided==unknown&&elapsed()<cap){
    auto text=packed(p.text);
    if(!seen_text.count(text)){
     leaf(canonical(true));
     if(!seen_text.count(text))throw runtime_error("entry trace/certificate disagreement");
     entry_log<<"{\\"serial\\":"<<enqueued<<",\\"depth\\":"<<depth
              <<",\\"rank\\":"<<seen_text.size()<<"}\\n";
    }
   }
   scored_enqueues+=p.decided>0;""")
    edit("   frontier.insert(std::move(st));", """   auto inserted=frontier.insert(std::move(st));
   if(shallow_share)by_depth.try_emplace(depth,by_priority).first->second.insert(inserted);""")
    edit("frontier.erase(frontier.begin());++beam_pruned;", "discard(frontier.begin());++beam_pruned;")
    edit("   auto st=*it;if(fair&&st->subtree>=0)++subtree_expanded.at(st->subtree);frontier.erase(it);",
         """   if(shallow_share&&(expanded+1)%8==0){
    it=*by_depth.begin()->second.rbegin();
    ++shallow_expansions;
   }
   auto st=*it;if(fair&&st->subtree>=0)++subtree_expanded.at(st->subtree);discard(it);""")
    edit('  o<<"{\\"composition_table_hits\\":"', '  o<<"{\\"shallow_expansions\\":"<<shallow_expansions<<",\\"composition_table_hits\\":"')
    edit('else if(arg=="--decision-trace")', '''else if(arg=="--entry"||arg=="--entry-shallow"){
  s.entry_certification=true;s.shallow_share=arg=="--entry-shallow";
  s.entry_log.open(s.out+".entry.jsonl");
  if(!s.entry_log)return 3;
 }else if(arg=="--decision-trace")''')
    edit("try{s.read(argv[1]);s.run();}", """try{
  s.read(argv[1]);
  if(s.entry_certification&&(s.enumlim||!s.blocked.empty()||s.tracker||s.use_dfs))
   throw runtime_error("entry certification requires the unrestricted, answer-free frontier");
  s.run();
 }""")
    return source


def build():
    path = WORK / "build"
    path.mkdir(exist_ok=True)
    original = BASE / "fixed_observer.cpp"
    patched = path / "frontentry.cpp"
    patched.write_text(modify(original.read_text()))
    return dict(base=pin(original), **compile_cpp(patched, path / "frontentry", path / "compile"))
