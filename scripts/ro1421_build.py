"""Materialize the observational patch over the pinned indexed practice decoder."""

def replace(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected one build anchor: {old!r}")
    return source.replace(old, new)


def instrument(source):
    source = replace(source, " bool fair=false;",
                     '#include "ro1421_trace.h"\n bool fair=false;')
    source = replace(source, "  int unknown=0;for",
                     "  ro_open();\n  int unknown=0;for")
    source = replace(source, "auto enqueue=[&](int depth,int subtree){",
                     "auto enqueue=[&](int depth,int subtree,int64_t parent=-1,int cell=-1,Mask allowed=0){")
    old = "   st->priority=(p.decided?p.sum/p.decided:-3.5)+partial_progress_bonus*double(p.decided)/max(1,unknown);"
    source = replace(source, old, """   double language=p.decided?p.sum/p.decided:-3.5;
   double progress=partial_progress_bonus*double(p.decided)/max(1,unknown);
   st->priority=language+progress;
   ro_add(st,parent,cell,allowed,language,progress);""")
    source = replace(source, "frontier.erase(frontier.begin());++beam_pruned;",
                     "ro_evict(**frontier.begin());frontier.erase(frontier.begin());++beam_pruned;")
    source = replace(source, "  enqueue(0,-1);", "  enqueue(0,-1);ro_family();")
    source = replace(source, "auto st=*it;if(fair", "auto st=*it;ro_visit(*st,truthrank);if(fair")
    old = "    if(ok&&propagate()){++legalchildren;enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree);if(depth==0)subtree_expanded.push_back(0);}else{++fails;if(bp<a)activity[bp]+=1.0;}"
    source = replace(source, old, """    if(ok&&propagate()){++legalchildren;
     Mask allowed=arm==0?Mask(1)<<y:full&~(Mask(1)<<y);
     enqueue(depth+1,depth==0?int(subtree_expanded.size()):st->subtree,st->serial,bv,allowed);
     if(depth==0)subtree_expanded.push_back(0);
    }else{++fails;if(bp<a)activity[bp]+=1.0;}""")
    source = replace(source, "   ++branch_nodes;propagated_children+=legalchildren;",
                     "   ro_family();\n   ++branch_nodes;propagated_children+=legalchildren;")
    return replace(source, 'else if(arg=="--all-keys")s.all_keys=true;else return 2;',
                   'else if(arg=="--all-keys")s.all_keys=true;'
                   'else if(arg=="--ro-diagnose")s.ro_diagnose=true;'
                   'else if(arg=="--ro-path")s.ro_path=true;else return 2;')


def ordered(source):
    source = replace(source, "#include <set>", "#include <set>\n#include <map>\n#include <compression.h>")
    source = replace(source, "bool truth=false;int subtree=-1;};",
                     "bool truth=false;int subtree=-1;off_t spill_offset=-1;size_t packed_size=0;};")
    source = replace(source, '#include "ro1421_trace.h"',
                     '#include "ro1421_trace.h"\n#include "ro1421_order.h"')
    source = replace(source, "  multiset<shared_ptr<BeamState>,BeamLess> frontier;",
                     """  Frontier frontier;
  DepthSchedule depth_schedule;
  Snapshots snapshots(out+".deferred",d.size(),all_keys);
  if(ro_depth_order&&(beam_width||fair||rowcomplete||tracker))
   throw runtime_error("ordered search requires uncapped binary branching and no tracker");""")
    source = replace(source, "st->domains=d;st->decided=p.decided;",
                     """st->decided=p.decided;
   if(ro_depth_order){
    snapshots.save(*st,d);
    ro_spilled_records=snapshots.records;ro_spilled_bytes=snapshots.spilled_bytes;
   }else st->domains=d;""")
    source = replace(source, "   frontier.insert(std::move(st));",
                     """   if(ro_depth_order)depth_schedule.add(st);
   frontier.insert(std::move(st));""")
    source = replace(source, "   auto it=prev(frontier.end());",
                     """   auto it=prev(frontier.end());
   if(ro_depth_order)it=frontier.find(depth_schedule.pick(frontier,expanded));""")
    source = replace(source, "frontier.erase(it);d=std::move(st->domains);int depth=st->depth;",
                     """frontier.erase(it);
   if(ro_depth_order)snapshots.restore(*st,d);else d=std::move(st->domains);
   int depth=st->depth;""")
    source = replace(source, """   int bv=prefix_choice();
   if(bv<0){
    Partial p=partial();""", """   int bv=all_keys?ro_all_key_cell():prefix_choice();
   if(all_keys&&bv<0){leaf();continue;}
   if(bv<0){
    Partial p=partial();""")
    source = replace(source, """    legacy_dfs(0,UINT64_MAX);exhaustive=true;status=certificates?"ALL":"UNSAT";""",
                     """    if(ro_depth_order)best_first();
    else{legacy_dfs(0,UINT64_MAX);exhaustive=true;status=certificates?"ALL":"UNSAT";}""")
    source = replace(source, r'       <<",\"evicted_depth\":"<<truth_pruned<<"}\n";',
                     r'''       <<",\"evicted_depth\":"<<truth_pruned<<",\"spilled_states\":"<<ro_spilled_records
       <<",\"spill_bytes\":"<<ro_spilled_bytes<<"}\n";''')
    return replace(source, 'else if(arg=="--ro-path")s.ro_path=true;else return 2;',
                   'else if(arg=="--ro-path")s.ro_path=true;'
                   'else if(arg=="--ro-depth-order")s.ro_depth_order=true;else return 2;')
