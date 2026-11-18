"""Preserve the 1428 W4 path and add L1249 as an explicit catalogue option."""
from ro1421_build import replace


def materialize(source):
    source = replace(source, '#include "vf1428_value.h"',
                     '#include "vf1428_value.h"\n#include <queue>\n#include "gf1430_screen.h"')
    source = replace(source, '#include <memory>', '#include <memory>\n#include <cmath>\n#include <limits>')
    source = replace(source, 'if(wide_moves)make_w4_catalogue();else makecatalogue();',
                     'if(wide_moves&&!gf_narrow)make_w4_catalogue();else makecatalogue();')
    source = replace(source, 'else if(arg=="--vf")s.vf_enabled=true;',
                     '''else if(arg=="--vf")s.vf_enabled=true;
 else if(arg=="--gf-l1249")s.gf_narrow=true;
 else if(arg=="--gf-key-only")s.branch_all=false;
 else if(arg=="--gf-screen"&&j+2<argc){
  s.gf_screen_mode=argv[++j];s.gf_answer_path=argv[++j];s.vf_enabled=true;
  if(s.gf_screen_mode!="gaps"&&s.gf_screen_mode!="left")return 2;
 }''')
    return replace(source, 's.read(argv[1]);s.vf_prepare();s.run();',
                   '''s.read(argv[1]);
 if(s.gf_screen_mode.empty()){s.vf_prepare();s.run();}else s.gf_screen();''').replace(
                       'catch(exception&e){cerr', 'catch(Stop&){cerr<<"practice cap\\n";return 4;}catch(exception&e){cerr')
