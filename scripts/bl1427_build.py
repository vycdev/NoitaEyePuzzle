"""Add a forced practice walk and alternative choices to the pinned W4 decoder."""
from ro1421_build import replace


def materialize(source):
    source = replace(source, " struct Partial{", """ struct BlBlocker{int cell, gap;};
 struct Partial{""")
    source = replace(source, " Partial partial(){", " Partial partial(vector<BlBlocker>* blockers=nullptr){")
    source = replace(source, "    if(need>=0){if(outp.need<0)", """    if(need>=0){
     if(blockers){
      int next=int(t);
      while(next<int(knowntext[b].size())&&knowntext[b][next]>=0)++next;
      blockers->push_back({need,next==int(knowntext[b].size())?INT32_MAX:next-int(t)});
     }
     if(outp.need<0)""")
    source = replace(source, '#include "ro1421_order.h"',
                     '#include "ro1421_order.h"\n#include "bl1427_choice.h"')
    source = replace(source, "   if(ro_depth_order){\n    snapshots.save",
                     "   if(ro_depth_order||bl_order){\n    snapshots.save")
    source = replace(source, "  enqueue(0,-1);ro_family();",
                     "  enqueue(0,-1);ro_family();bl_keep_planted(frontier);")
    source = replace(source, "   if(ro_depth_order)snapshots.restore",
                     "   if(ro_depth_order||bl_order)snapshots.restore")
    source = replace(source, "   if(all_keys&&bv<0){leaf();continue;}",
                     """   if(bl_order)bv=bl_choice(bv,st->decided);
   if(all_keys&&bv<0){leaf();continue;}""")
    source = replace(source, """   int y=bit(opts),baseline=inverse?(br+n-1)%n:(br+1)%n;
   if(bp<a&&support<n&&(opts&(Mask(1)<<baseline)))y=baseline;""",
                     """   int y=bl_split(bv);""")
    source = replace(source, "   ro_family();\n   ++branch_nodes;",
                     "   ro_family();bl_keep_planted(frontier);\n   ++branch_nodes;")
    source = replace(source, "    if(ro_depth_order)best_first();",
                     "    if(ro_depth_order||bl_order||bl_walk)best_first();")
    source = replace(source, "  ro_open();", """  if(bl_walk&&(!tracker||!ro_diagnose||ro_depth_order||beam_width||rowcomplete))
   throw runtime_error("forced walk needs an uncapped tracked binary practice run");
  if(bl_order&&(beam_width||fair||rowcomplete||(tracker&&!bl_walk)))
   throw runtime_error("decision orders require an uncapped binary practice run");
  ro_open();""")
    return replace(source, 'else if(arg=="--ro-depth-order")s.ro_depth_order=true;else return 2;',
                   '''else if(arg=="--ro-depth-order")s.ro_depth_order=true;
 else if(arg=="--bl-walk")s.bl_walk=true;
 else if(arg=="--bl-order"&&j+1<argc){s.bl_order=stoi(argv[++j]);if(s.bl_order<1||s.bl_order>3)return 2;}
 else return 2;''')
