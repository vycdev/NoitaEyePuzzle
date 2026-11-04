"""Controlled V1/V2 implementation repair; every original receipt is retained.

V1uses the eight Stage1orderings and a32M-node Luby unit, so the fast known
12.47M-node control need not wait for the31st restart. V2indexes every short
conflict literal by(glyph,site), checking only clauses touched by a new binding.
Any fully matched forbidden tuple is detected at its last new binding. These
changes alter no legal completion, and reduced full-set controls repeat first.
"""
from n1x995_common import *
from n1x995_stage2 import controls
def build():
 s=(ROOT/'scripts/n1x995_engine.cpp').read_text()
 old='struct Clause{vector<pair<int,int>> literals;}; vector<Clause> clauses;'
 new='''struct Clause{vector<pair<int,int>> literals;};
array<Clause,512> clauses;array<bool,512> occupied{};vector<int> watchers[NN*NN];int next_clause=0;
void clear_clauses(){for(int i=0;i<512;i++)if(occupied[i]){for(auto [l,p]:clauses[i].literals)watchers[l*NN+p].clear();occupied[i]=false;}next_clause=0;}
''';assert old in s;s=s.replace(old,new)
 old=' if(clauses.size()==512)clauses.erase(clauses.begin());clauses.push_back(move(c));learned++;'
 new=''' int id=next_clause;next_clause=(next_clause+1)%512;
 if(occupied[id])for(auto [l,p]:clauses[id].literals){auto&v=watchers[l*NN+p];v.erase(remove(v.begin(),v.end(),id),v.end());}
 clauses[id]=move(c);occupied[id]=true;
 for(auto [l,p]:clauses[id].literals)watchers[l*NN+p].push_back(id);learned++;''';assert old in s;s=s.replace(old,new)
 old=' s.q[lab]=site;s.owner[site]=lab;s.why[lab]=why;return true;'
 new=''' s.q[lab]=site;s.owner[site]=lab;s.why[lab]=why;
 if(search_mode==2)for(int id:watchers[lab*NN+site]){
  bool hit=true;Deps explanation;
  for(auto [l,p]:clauses[id].literals){checks++;if(s.q[l]!=p){hit=false;break;}explanation|=s.why[l];}
  if(hit){conflict=explanation;fails[3]++;return false;}
 }
 return true;''';assert old in s;s=s.replace(old,new)
 start=s.index(' if(search_mode==2)for(auto&c:clauses){');end=s.index(' bool changed=true;',start);s=s[:start]+s[end:]
 old='''  if(!bind995(child,lab,site,d))abort();
  child.body[chosen].why|=d;advance(child.body[chosen],a);
  uint64_t before=witnesses;Deps result=search(child,depth+1);'''
 new='''  bool valid=bind995(child,lab,site,d);
  uint64_t before=witnesses;Deps result;
  if(valid){child.body[chosen].why|=d;advance(child.body[chosen],a);result=search(child,depth+1);}else result=conflict;''';assert old in s;s=s.replace(old,new)
 s=s.replace('rng.seed(seed);','if(search_mode>=10)search_mode-=10; rng.seed(seed);')
 s=s.replace('  clauses.clear();','  clear_clauses();')
 s=s.replace('ordering(true);localnodes=0;restart_cut=false;nodebudget=1048576ULL*luby(r);','rng.seed(seed+(r-1)%8);ordering(true);localnodes=0;restart_cut=false;nodebudget=33554432ULL*luby(r);')
 path=ROOT/'scripts/n1x995_engine_r2.cpp';path.write_text(s);subprocess.run(['clang++','-O3','-std=c++17',str(path),'-o',str(G/'engine_r2')],check=True,capture_output=True)
 write(R/'REVISION_BUILD995.json',dict(parent_source_sha256=sha(ROOT/'scripts/n1x995_engine.cpp'),source_sha256=sha(path),binary_sha256=sha(G/'engine_r2'),changes=['V1:32MnodeLubyunit,8replayedStage1orderings','V2:exactliteralindexinsteadoffullclausescans'],truth_information_unchanged=True))
def main():
 clock('stage2_revision_begin');build();original=read(R/'PILOT995.json');write(R/'PILOT_REVISION1_995.json',original);write(R/'BEST_REVISION1_995.json',read(R/'BEST995.json'));write(R/'WRONG_COST_REVISION1_995.json',read(R/'WRONG_COST995.json'));scores=[]
 for mode in [11,12]:
  controls(mode);rows=[]
  for i in range(4):
   p=dev(i);p.update(cap=60,variant=mode,seed=995100000+100*i if mode==11 else 995210012);_,s=solve(f'pilot_v{mode}_p{i}',**p);rows.append(s)
  seal(f'PILOT_V{mode}_SEAL995.json',rows);count=0
  for i,s in enumerate(rows):
   answer=read(S981/f'answers/ladder2_{i}.json');got=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()][:-1];exact=any(w['keyword']==answer['w']and w['q']==answer['q']for w in got);s['exact']=exact
   if s['status']=='EXHAUSTIVE':assert exact;count+=1
  label='VAR_CUTS_1X'if count>=3 else'VAR_PARTIAL'if count==2 else'VAR_SAME_WALL';scores.append(dict(variant=mode-10,runtime_mode=mode,revision=2,label=label,exhausted=count,rows=rows));clock('stage2_revision_pilot_checkpoint',variant=mode-10,label=label,exhausted=count)
 scores +=[x for x in original['variants']if x['variant']==3]
 write(R/'PILOT995.json',dict(variants=scores,earlier_measurements='PILOT_REVISION1_995.json; not regraded',repair='V1restartunit/orderreplay;V2literalindex;both repeat controls before timing'))
 selected=min(scores,key=lambda x:(-x['exhausted'],sum(r['wall_seconds']for r in x['rows']),x['variant']));mode=selected.get('runtime_mode',selected['variant']);long=[]
 for i in range(4):
  p=dev(i);p.update(cap=300,variant=mode,seed=995100000+100*i if mode==11 else 995210012 if mode==12 else 995210003,backend='cp'if mode==3 else'cpp');_,s=solve(f'long_r2_v{mode}_p{i}',**p);long.append(s)
 seal('LONG_R2_OUTPUT_SEAL995.json',long);write(R/'BEST995.json',dict(best=mode,display_variant=selected['variant'],ladder_variant=mode if any(x['label']!='VAR_SAME_WALL'for x in scores)else 0,long=long))
 wrong=[]
 from n1x995_physical_a4 import encrypt
 for model in ['CL','A4']:
  for i in range(4):
   p=dev(i);answer=read(S981/f'answers/ladder2_{i}.json');word=answer['w']
   if model=='A4':
    rng=random.Random(995220000+i);word=[rng.randrange(27),rng.randrange(27),0,0];p['cipher']=encrypt('M61_A4',word,answer['q'],answer['source']['plaintext'])
   rng=random.Random(995221000+i);domain=list(itertools.product(range(27),repeat=4))if model=='CL'else list(itertools.product(range(27),range(27),[0],[0]));words=rng.sample([w for w in domain if list(w)!=word],20)
   for k,w in enumerate(words):
    p.update(domains=[[v]for v in w],cap=10,variant=mode,model=model,seed=995100000+100*i if mode==11 else 995210012 if mode==12 else 995210003,backend='cp'if mode==3 else'cpp');got,s=solve(f'wrongcost_r2_{model}_p{i}_{k}',**p);assert not got;wrong.append(s)
 write(R/'WRONG_COST995.json',dict(rows=wrong,revision=2,rule='Same frozen20wrongkeywords/plant repeated for revised selected implementation; capped refutations remain unresolved.'))
 if (G/'REVISION_PENDING995.json').exists():(G/'REVISION_PENDING995.json').unlink()
 clock('stage2_revision_complete',selected=selected['variant'])
if __name__=='__main__':main()
