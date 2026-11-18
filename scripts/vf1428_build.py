"""Install exact emission decisions in the step 1427 practice decoder."""
from ro1421_build import replace


def materialize(source):
    source = replace(source, '''struct BeamState{vector<Mask> domains;''',
                     '''struct BeamState{vector<Mask> domains;vector<pair<int,int>> vf_history;''')
    source = replace(source, '#include "bl1427_choice.h"',
                     '#include "bl1427_choice.h"\n#include "vf1428_value.h"')
    source = replace(source, '''ok=composition(l.b,0,l.f,0,l.c,0)&&composition(l.f,1,l.b,1,l.c,1);''',
                     '''ok=l.f<0||(composition(l.b,0,l.f,0,l.c,0)&&composition(l.f,1,l.b,1,l.c,1));''')
    source = replace(source, '''   Partial p=partial();if(p.bad){++invalid_suffixes;return;}
   scored_enqueues''', '''   if(vf_enabled&&!vf_close()){++invalid_suffixes;return false;}
   Partial p=vf_enabled?vf_partial():partial();if(p.bad){++invalid_suffixes;return false;}
   scored_enqueues''')
    source = replace(source, '''   if(ro_depth_order||bl_order){
    snapshots.save''',
                     '''   if(vf_enabled)st->vf_history=vf_history;
   if(ro_depth_order||bl_order||vf_enabled){
    snapshots.save''')
    source = replace(source, '''   frontier_peak=max(frontier_peak,frontier.size());
  };''',
                     '''   frontier_peak=max(frontier_peak,frontier.size());
   return true;
  };''')
    source = replace(source, '''  enqueue(0,-1);ro_family();bl_keep_planted(frontier);''',
                     '''  bool root_live=enqueue(0,-1);ro_family();if(root_live)bl_keep_planted(frontier);''')
    source = replace(source, '''   if(ro_depth_order||bl_order)snapshots.restore(*st,d);else d=std::move(st->domains);''',
                     '''   if(ro_depth_order||bl_order||vf_enabled)snapshots.restore(*st,d);else d=std::move(st->domains);
   if(vf_enabled){vf_unwind(0);for(auto [id,x]:st->vf_history)vf_attach(id,x);}''')
    source = replace(source, '''   int bv=all_keys?ro_all_key_cell():prefix_choice();''', '''   const int emission=vf_enabled?vf_pending():-1;
   if(emission>=0){
    const auto& target=vf_hidden[emission];
    const size_t mark=trail.size(), history_mark=vf_history.size();
    int rank=0,accepted=0;
    for(const auto& candidate:vf_candidates(emission)){
     if(elapsed()>=cap)throw Stop();
     ++rank;
     int x=candidate.letter;
     Mask allowed=Mask(1)<<readers[x];
     bool live=vf_confirm(emission,x)&&enqueue(depth+1,-1,st->serial,target.cell,allowed);
     if(live)++accepted;else ++fails;
     if(ro_diagnose&&current_true)ro_events<<"V\\t"<<depth<<'\\t'<<target.body<<'\\t'<<target.offset
      <<'\\t'<<x<<'\\t'<<rank<<'\\t'<<(live?accepted:0)<<'\\t'<<candidate.score
      <<'\\t'<<(truthvals[target.cell]==readers[x])<<'\\n';
     if(ro_diagnose&&current_true&&live&&truthcompatible()){
      for(size_t h=history_mark;h<vf_history.size();++h){
       const auto& forced=vf_hidden[vf_history[h].first];
       ro_events<<"H\\t"<<depth+1<<'\\t'<<forced.body<<'\\t'<<forced.offset<<'\\n';
      }
     }
     undo(mark);vf_unwind(history_mark);
    }
    ro_family();bl_keep_planted(frontier);
    ++branch_nodes;propagated_children+=accepted;
    continue;
   }
   int bv=all_keys?ro_all_key_cell():prefix_choice();''')
    source = replace(source, '''   size_t mark=trail.size();
   int legalchildren''',
                     '''   size_t mark=trail.size(),vf_mark=vf_history.size();
   int legalchildren''')
    source = replace(source, '''    undo(mark);
   }
   }
   ro_family();bl_keep_planted(frontier);''',
                     '''    undo(mark);if(vf_enabled)vf_unwind(vf_mark);
   }
   }
   ro_family();bl_keep_planted(frontier);''')
    source = replace(source, 'if(ro_depth_order||bl_order||bl_walk)best_first();',
                     'if(ro_depth_order||bl_order||bl_walk||vf_enabled)best_first();')
    source = replace(source, 'else if(arg=="--bl-walk")s.bl_walk=true;',
                     'else if(arg=="--bl-walk")s.bl_walk=true;\n else if(arg=="--vf")s.vf_enabled=true;')
    return replace(source, 's.read(argv[1]);s.run();', 's.read(argv[1]);s.vf_prepare();s.run();')
