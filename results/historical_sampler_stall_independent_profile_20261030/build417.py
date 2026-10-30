"""Copy the allowed source kernel and add only a fixed-count route and trace."""
from pathlib import Path
p=Path(__file__).resolve().parent
src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_rung_n9_20261029/profile289.cpp').read_text()
src=src.replace('double cap=stod(argv[3]);','uint64_t target=stoull(argv[3]);')
src=src.replace('if(argc!=6)return 2;', 'if(argc!=6)return 2;\n ofstream trace(string(argv[2])+".depth",ios::binary);')
src=src.replace('while(chrono::duration<double>(Clock::now()-start).count()<cap){\n  for(int batch=0;batch<256;batch++){','while(draws<target){\n  for(int batch=0;batch<256 && draws<target;batch++){')
src=src.replace('if(!valid){proposal_seconds+=chrono::duration<double>(Clock::now()-phase).count();continue;}','if(!valid){cerr<<"proposal generation exhausted";return 3;}')
src=src.replace('decode_seconds+=chrono::duration<double>(Clock::now()-phase).count(); ++depths[prefix];', 'decode_seconds+=chrono::duration<double>(Clock::now()-phase).count(); uint16_t d=prefix;trace.write(reinterpret_cast<char*>(&d),sizeof(d)); ++depths[prefix];')
src=src.replace('double proposal_seconds=0,decode_seconds=0,aggregate_seconds=0;', 'double proposal_seconds=0,decode_seconds=0,aggregate_seconds=0,independent_seconds=0;')
src=src.replace('if(!ok)continue;\n   ++full;', '''auto independent_start=Clock::now();
   vector<Vec> inv(a,Vec(n)); for(int b=0;b<a;b++)for(int j=0;j<n;j++)inv[b][actions[b][j]]=j;
   int depth2=0; bool ok2=true; string text2;
   for(const auto& row:ct){Vec pos=sites;
    for(int c:row){int b=0;while(b<a && pos[c]!=read[b])b++;
     if(b==a){ok2=false;break;} ++depth2;text2+=char('0'+b);
     for(int &x:pos)x=inv[b][x];
    } if(!ok2)break;
   }
   independent_seconds+=chrono::duration<double>(Clock::now()-independent_start).count();
   if(depth2!=prefix || ok2!=ok || text2!=text){cerr<<"independent decoder disagreement";return 4;}
   if(!ok)continue;
   phase=Clock::now(); ++full;''')
src=src.replace('<<",\"decode_seconds\":"<<decode_seconds', '<<",\"independent_seconds\":"<<independent_seconds<<",\"decode_seconds\":"<<decode_seconds')
src=src.replace('<<",\\"aggregate_seconds\\":"<<aggregate_seconds', '<<",\\"independent_seconds\\":"<<independent_seconds<<",\\"aggregate_seconds\\":"<<aggregate_seconds')
src=src.replace('double proposal_seconds=0,decode_seconds=0,aggregate_seconds=0,independent_seconds=0;', 'double proposal_seconds=0,decode_seconds=0,aggregate_seconds=0,independent_seconds=0,trace_seconds=0,output_seconds=0;')
src=src.replace('uint16_t d=prefix;trace.write(reinterpret_cast<char*>(&d),sizeof(d));', 'auto trace_start=Clock::now();uint16_t d=prefix;trace.write(reinterpret_cast<char*>(&d),sizeof(d));trace_seconds+=chrono::duration<double>(Clock::now()-trace_start).count();')

src=src.replace(' cerr<<"{\\"draws\\":"<<draws', ' output_seconds=chrono::duration<double>(Clock::now()-output_start).count(); cerr<<"{\\"trace_seconds\\":"<<trace_seconds<<",\\"output_seconds\\":"<<output_seconds<<",\\"draws\\":"<<draws')
src=src.replace('for(auto&[s,count]:found)out<<count', 'auto output_start=Clock::now();trace.close(); for(auto&[s,count]:found)out<<count')
src=src.replace('output_seconds=chrono::duration<double>(Clock::now()-output_start).count(); cerr<<"{\\\"trace_seconds\\\":"<<trace_seconds<<",\\\"output_seconds\\\":"<<output_seconds<<",\\\"draws\\\":"<<draws<<",\\\"distinct_legal_keys', 'cerr<<"{\\\"draws\\\":"<<draws<<",\\\"distinct_legal_keys')
assert 'draws<target' in src and '.depth' in src and 'count()<cap' not in src
(p/'kernel417.cpp').write_text(src)
source=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/full_partition_scaling_20261029/source_probability.py').read_text()
source=source.replace('from source_bounds import openings,old','from source_helpers417 import openings,old')
(p/'source_probability417.py').write_text(source)
