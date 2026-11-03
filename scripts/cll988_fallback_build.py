"""Swap only the action-table generator into a copy of unchanged981 search."""
from cll988_common import *
from cll988_fallback_models import *
def build():
 original=(ROOT/'scripts/lfn981_engine.cpp').read_text();s=original.replace('#include <iostream>','#include <iostream>\n#include <fstream>')
 s=s.replace('vector<int> dom[4]', 'vector<uint8_t> supplied_actions;\nvector<int> dom[4]')
 anchor=' State s{};fill(s.q,s.q+N,-1);'
 injection=' if(!supplied_actions.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)pull[a][w[a%4]][p]=supplied_actions[((w[0]*27+w[1])*A+a)*N+p];\n'
 s=s.replace(anchor,injection+anchor)
 s=s.replace('int main(){','int main(int argc,char**argv){\n if(argc!=2)return 4;ifstream f(argv[1],ios::binary);supplied_actions=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied_actions.empty())return 5;')
 target=ROOT/'scripts/cll988_fallback_engine.cpp';target.write_text(s)
 # Explicitly restore the generator adapter and prove search source unchanged.
 restored=s.replace('#include <iostream>\n#include <fstream>','#include <iostream>').replace('vector<uint8_t> supplied_actions;\n','').replace(injection,'').replace('int main(int argc,char**argv){\n if(argc!=2)return 4;ifstream f(argv[1],ios::binary);supplied_actions=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied_actions.empty())return 5;','int main(){')
 assert restored==original
 subprocess.run(['clang++','-O3','-std=c++17',str(target),'-o',str(G/'fallback_engine')],check=True,capture_output=True)
 return dict(original_sha256=sha(ROOT/'scripts/lfn981_engine.cpp'),adapted_sha256=sha(target),search_source_identical_after_removing_generator_adapter=True)
if __name__=='__main__':print(build())
