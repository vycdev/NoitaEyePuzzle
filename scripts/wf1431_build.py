"""Attach whole-word branches to the pinned step 1430 L1249 adapter."""
from ro1421_build import replace


def materialize(source):
    # Remove a historical standard-library include from inside Solver. It was
    # already included transitively, but word search does not need it there.
    source = replace(source, '#include "mc1383_eval.h"',
                     '#include "mc1383_eval.h"\n#include <array>')
    source = replace(source, 'struct Solver{',
                     '#include "wf1431_model.h"\nstruct Solver{')
    source = replace(source, '#include "gf1430_screen.h"',
                     '#include "gf1430_screen.h"\n#include "wf1431_search.h"')
    source = replace(source, 'double priority;int decided,depth;',
                     'double priority,wf_sum;int decided,depth,wf_letters,wf_fallback;')
    source = replace(source, '  observation_summary();',
                     '  wf_metrics();\n  observation_summary();')
    source = replace(source, '   if(all_keys){\n    if(!wide_moves',
                     '   if(wf_enabled)wf_best_first();\n   else if(all_keys){\n    if(!wide_moves')
    source = replace(source, ' else if(arg=="--gf-l1249")',
                     ''' else if(arg=="--wf-words"&&j+1<argc){
  s.wf_enabled=true;s.vf_enabled=true;s.wf_model.load(argv[++j]);
 }
 else if(arg=="--wf-letters"){s.wf_enabled=true;s.vf_enabled=true;s.wf_letter_only=true;}
 else if((arg=="--wf-reach"||arg=="--wf-rank")&&j+1<argc){
  s.wf_rank=arg=="--wf-rank";s.wf_answer_path=argv[++j];
 }
 else if(arg=="--gf-l1249")''')
    return replace(source, ' if(s.gf_screen_mode.empty()){s.vf_prepare();s.run();}else s.gf_screen();',
                   ''' if(!s.wf_answer_path.empty()){s.vf_prepare();s.wf_walk();}
 else if(s.gf_screen_mode.empty()){s.vf_prepare();s.run();}else s.gf_screen();''')
