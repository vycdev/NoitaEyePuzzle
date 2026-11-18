"""Materialize the lazy search and a resource-bounded 1431 reference."""
from ro1421_build import replace


def materialize(source, snapshots):
    snapshots = replace(snapshots, '   if(unlink(filename.c_str())!=0)throw runtime_error("cannot unlink local queue spill");\n', "")
    snapshots = replace(snapshots, " size_t stored=size?size:bytes;", """ size_t stored=size?size:bytes;
  if(stored>(15ull<<30)-spilled_bytes)throw WlSpillLimit();""")
    snapshots = replace(snapshots, "void restore(BeamState& state,vector<Mask>& domains){",
                        "void restore(BeamState& state,vector<Mask>& domains,bool consume=true){")
    snapshots = replace(snapshots, """   domains=std::move(state.domains);
   in_memory-=bytes;""", """   if(consume){domains=std::move(state.domains);in_memory-=bytes;}
   else domains=state.domains;""")
    source = replace(source, "#include <array>", "#include <array>\n#include <optional>")
    source = replace(source, "struct Stop{};", "struct Stop{};\nstruct WlSpillLimit:Stop{};\nstruct WlFirst{};")
    source = replace(source, " double firstcert=-1;",
                     " double firstcert=-1;\n bool wl_first=false,wl_lazy=false,wl_spill_capped=false;")
    source = replace(source, "if(!havecert||e.lm>certeval.lm){havecert=true;certkey=k;certeval=e;}",
                     "if(!havecert||e.lm>certeval.lm){havecert=true;certkey=k;certeval=e;}\n   if(wl_first)throw WlFirst();")
    source = replace(source, '#include "ro1421_order.h"', '#include "wl1432_snapshots.h"')
    source = replace(source, '#include "wf1431_search.h"',
                     '#include "wf1431_search.h"\n#include "wl1432_search.h"')
    source = replace(source, "  wf_metrics();", "  wf_metrics();\n  wl_metrics();")
    source = replace(source, "   if(wf_enabled)wf_best_first();",
                     "   if(wl_lazy)wl_best_first();\n   else if(wf_enabled)wf_best_first();")
    source = replace(source, '  }catch(Stop&){status="CAPPED";}output();',
                     '''  }catch(WlFirst&){status="FIRST";}
  catch(WlSpillLimit&){wl_spill_capped=true;status="CAPPED";}
  catch(Stop&){status="CAPPED";}output();''')
    source = replace(source, ' else if(arg=="--vf")',
                     ''' else if(arg=="--wl-lazy")s.wl_lazy=true;
 else if(arg=="--wl-first")s.wl_first=true;
 else if(arg=="--vf")''')
    source = replace(source, "if(!s.wf_answer_path.empty()){s.vf_prepare();s.wf_walk();}",
                     """if(!s.wf_answer_path.empty()){
  s.vf_prepare();
  if(s.wl_lazy&&!s.wf_rank)s.wl_walk();else s.wf_walk();
 }""")
    return source, snapshots
