"""Independent saved-call census and complete-naming prefix re-encryption."""
from gq1043_common import *
import collections,itertools
def full_controls(exe):
 assert (R/'REPLAY_OUTPUT_SEAL1043.json').exists()
 ctx={};tree=ast.parse((ROOT/'scripts/rt1023_common.py').read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ['readers','action','physical']];exec(compile(ast.Module(body=nodes,type_ignores=[]),'physical1043','exec'),ctx)
 rows=[]
 for case in read(P40/'PLANTS1040.json')['cases']:
  check(case['answer']);ans=read(case['answer']['path']);d=read(case['input']['path']);a=d['a'];physical=ctx['physical']
  pt,ct=physical(83,a,ans['w'],ans['q'],text=ans['text']);assert pt==ans['text']and ct==d['ct'];assert physical(83,a,ans['w'],ans['q'],ct=d['ct'])[0]==ans['text']
  ev,ll=events(d['ct']);truth=''.join(chr(97+ans['text'][e['bodies'][0]][e['position']])for e in ev);word=ans['w'][0]*a+ans['w'][1]
  inp=G/f'verification/true_curve_{case["case"]}.in';out=G/f'verification/true_curve_{case["case"]}.json'
  inp.write_text(encode(d,kind=5)+str(len(truth)+1)+'\n'+'\n'.join((truth[:k]or'-')+' '+str(word)for k in range(len(truth)+1))+'\n')
  with inp.open()as f,out.open('w')as o:subprocess.run([str(exe)],stdin=f,stdout=o,check=True,timeout=120)
  result=read(out);assert result['failures']==0
  rows.append(dict(case=case['case'],A=a,full_characters=sum(map(len,pt)),full_encrypt_decrypt_exact=True,all_true_event_prefixes_legal=True,true_prefix_count=len(truth)+1,true_prefix_input=pin(inp),true_prefix_output=pin(out)))
 return rows
def null_controls():
 rows=[]
 def lcp(x,y):return next((i for i,(a,b)in enumerate(zip(x,y))if a!=b),min(len(x),len(y)))
 def pattern(v):
  seen={};return[seen.setdefault(x,len(seen))for x in v]
 for c in read(P40/'PLANTS1040.json')['cases']:
  p=read(c['input']['path'])['ct'];n=read(c['null']['path'])['ct'];cert=read(c['null_certificate']['path']);flat=sum(p,[]);nf=sum(n,[])
  checks=dict(histograms=all(collections.Counter(x)==collections.Counter(y)for x,y in zip(p,n)),forks=all(lcp(p[i],p[j])==lcp(n[i],n[j])for i,j in itertools.combinations(range(9),2)),e1_w1_mask=[x==y for x,y in zip(p[0],p[1])]==[x==y for x,y in zip(n[0],n[1])],no_doubles=all(x!=y for b in n for x,y in zip(b,b[1:])),fixed_borders=all(not v or x==y for v,x,y in zip(cert['fixed'],flat,nf)),protected_permutation=all(not v or y==cert['permutation'][x]for v,x,y in zip(cert['mask'],flat,nf)),isomorphs=all(pattern(n[h['i']][h['s']:h['t']])==pattern(n[h['j']][h['u']:h['v']])and len(n[h['i']][h['s']:h['t']])-len(set(n[h['i']][h['s']:h['t']]))==h['rich']and sum(x==y for x,y in zip(n[h['i']][h['s']:h['t']],n[h['j']][h['u']:h['v']]))==h['literal']for h in cert['blocks']),change_floor=sum(x!=y for x,y in zip(flat,nf))>=30)
  free=[i for i in range(len(flat))if not cert['fixed'][i]and not cert['mask'][i]];checks['free_change_floor']=sum(flat[i]!=nf[i]for i in free)>=max(1,len(free)//10);assert all(checks.values())
  rows.append(dict(case=c['case'],checks=checks))
 return rows
def parse(path):
 tok=iter(Path(path).read_text().split());n,a,m=int(next(tok)),int(next(tok)),int(next(tok));cap=float(next(tok));width,depth,kind=[int(next(tok))for _ in range(3)];ct=[];cr=[]
 for _ in range(m):
  ll,cl=int(next(tok)),int(next(tok));ct.append([int(next(tok))for _ in range(ll)]);cr.append([int(next(tok))for _ in range(cl)])
 assert list(tok)==[]
 return dict(n=n,a=a,ct=ct,cr=cr),dict(cap=cap,width=width,depth=depth,kind=kind)
def build():
 base=(ROOT/'scripts/m76_1025_oracle.cpp').read_text().split('int main(')[0]
 end=' }return true;\n}'
 assert end in base
 completion=r'''
 }
 // Complete the inferred naming to an explicit 83-symbol bijection.
 int next=0;for(int g=0;g<n;g++)if(q[g]<0){while(used[next]>=0)next++;q[g]=next;used[next]=g;}
 for(int g=0;g<n;g++)if(used[q[g]]!=g)return false;
 // Re-encrypt each supplied body prefix using independent physical positions.
 for(int j=0;j<m;j++){
  int physical[83];iota(physical,physical+n,0);
  for(int p=0;p<(int)crib[j].size();p++){
   int l=crib[j][p],origin=find(physical,physical+n,readers[l])-physical;
   if(origin==n||used[origin]!=cipher[j][p])return false;
   for(int o=0;o<n;o++)physical[o]=destinations[word][l][physical[o]];
  }
 }
 return true;
}'''
 base=base.replace(end,completion)
 main=r'''
int main(){double cc;int width,kind;if(!(cin>>n>>a>>m>>cc>>width>>depth>>kind))return 2;
 cipher.resize(m);known.resize(m);for(int j=0;j<m;j++){int ll,cl;cin>>ll>>cl;cipher[j].resize(ll);known[j].resize(cl);for(int&v:cipher[j])cin>>v;for(int&v:known[j])cin>>v;}
 for(int l=0;l<a;l++)readers.push_back(n==83&&a==27?3*l:n*l/a);
 for(int x=0;x<a;x++)for(int k=0;k<a;k++)destinations.push_back(build(x,k));
 vector<pair<int,vector<int>>>ev;for(int p=0;p<depth;p++){vector<vector<int>>groups;for(int j=0;j<m;j++){int g=-1;for(int i=0;i<int(groups.size());i++)if(equal(cipher[j].begin(),cipher[j].begin()+p+1,cipher[groups[i][0]].begin())){g=i;break;}if(g<0)groups.push_back({j});else groups[g].push_back(j);}for(auto v:groups)ev.push_back({p,v});}
 int queries;cin>>queries;long failures=0,characters=0;for(int qi=0;qi<queries;qi++){string code;int word;cin>>code>>word;if(code=="-")code.clear();vector<vector<int>>crib(m);
 if(code.size()>ev.size()||word<0||word>=a*a)return 3;
 for(size_t z=0;z<code.size();z++)for(int j:ev[z].second){crib[j].push_back(code[z]-97);characters++;}
 if(!legal(crib,word)){failures++;cout<<"{\"type\":\"failure\",\"query\":"<<qi<<",\"word\":"<<word<<"}\n";}}
 cout<<"{\"queries\":"<<queries<<",\"characters\":"<<characters<<",\"failures\":"<<failures<<"}\n";return failures?1:0;}
'''
 src=ROOT/'scripts/gq1043_prefix.cpp';src.write_text(base+main);exe=G/'prefix_reencrypt'
 subprocess.run(['clang++','-std=c++17','-O3',str(src),'-o',str(exe)],check=True)
 write(R/'PREFIX_BUILD1043.json',dict(source=pin(src),binary=pin(exe),parent_oracle=pin(ROOT/'scripts/m76_1025_oracle.cpp'),scope='Independent origin-to-site action composition and global fixed-point naming. Complete unused naming by exact bijection, independently re-encrypt every supplied prefix. No GROW2 search/score includes.'))
 return exe
def main():
 clock('recount_start');exe=build();calls=[json.loads(s)for s in(G/'CALLS1043.jsonl').read_text().splitlines()];assert len({z['name']for z in calls})==len(calls)
 groups={};census=[];occurrences=0;characters=0
 for c in calls:
  for k in ['input','output','binary','model']:check(c[k])
  d,settings=parse(c['input']['path']);ev,ll=events(d['ct'],settings['depth']);signature=hashlib.sha256(json.dumps([d['n'],d['a'],d['ct']],separators=(',',':')).encode()).hexdigest()
  groups.setdefault(signature,dict(d=d,settings=settings,calls=[]))['calls'].append(c)
  fronts=0;count=0;chars=0;tested=0;last=None;serialization_ties=0
  for row in map(json.loads,Path(c['output']['path']).read_text().splitlines()):
   if row['type']=='summary':last=row;continue
   assert row['type']=='frontier';step=row['step'];assert step==fronts;fronts+=1
   assert row['bodies']==ev[step]['bodies']and row['position']==ev[step]['position']and row['complete_depth']==min(ll[step+1]);assert len(row['prefixes'])==row['retained']
   codes=[];scores=[]
   for code,score,nwords,word in row['prefixes']:
    assert len(code)==step+1 and 0<=word<d['a']**2 and nwords>0;codes.append(code);scores.append(score);count+=1;chars+=sum(ll[step+1])
   assert len(set(codes))==len(codes)
   # The engine emits 15 significant digits. Distinct native doubles may become
   # an apparent tie in that serialization; do not invent a new tie-break order.
   for (left,ls),(right,rs)in zip(zip(codes,scores),zip(codes[1:],scores[1:])):
    assert ls>=rs-1e-10,(c['name'],step,left,ls,right,rs)
    serialization_ties+=abs(ls-rs)<=1e-10 and left>right
   tested+=row['tested_candidates']
  assert last==c['summary']and last['keys']==0 and last['steps']==fronts
  occurrences+=count;characters+=chars
  census.append(dict(name=c['name'],settings=settings,frontiers=fronts,emitted_prefix_occurrences=count,emitted_body_characters=chars,tested_language_candidates=tested,completed_wave_candidate_nodes_per_second=tested/last['seconds'],summary=last,extension_tests_per_second=last['extension_tests']/last['seconds'],serialized_near_ties_without_invented_reordering=serialization_ties,seals=True,packet_signature=signature))
 write(G/'CENSUS1043.json',census);clock('recount_census_complete',calls=len(calls),prefix_occurrences=occurrences)
 write(R/'NODE_RATES1043.json',dict(definition='Completed-wave prospective child nodes tested for legality divided by native elapsed seconds. For a capped partial wave this is a lower bound. Extension tests are separately reported keyword checks, not unique nodes.',calls=[dict(name=z['name'],completed_wave_candidate_nodes=z['tested_language_candidates'],native_seconds=z['summary']['seconds'],candidate_nodes_per_second=z['completed_wave_candidate_nodes_per_second'],extension_tests_per_second=z['extension_tests_per_second'])for z in census]))
 verification=[];distinct=0;uniquechars=0
 for signature,group in groups.items():
  witnesses=set()
  for c in group['calls']:
   for row in map(json.loads,Path(c['output']['path']).read_text().splitlines()):
    if row['type']=='frontier':witnesses.update((p[0],p[3])for p in row['prefixes'])
  items=sorted(witnesses);distinct+=len(items);d=group['d'];depth=group['settings']['depth']
  for start in range(0,len(items),25000):
   subset=items[start:start+25000];stem=f'prefix_{signature[:12]}_{start:07}';inp=G/f'verification/{stem}.in';out=G/f'verification/{stem}.jsonl'
   inp.write_text(encode(d,cap=180,depth=depth,kind=5)+str(len(subset))+'\n'+'\n'.join(code+' '+str(word)for code,word in subset)+'\n');began=time.monotonic()
   with inp.open()as f,out.open('w')as o:p=subprocess.run([str(exe)],stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=180)
   rows=[json.loads(s)for s in out.read_text().splitlines()];assert p.returncode==0 and len(rows)==1 and rows[0]['queries']==len(subset)and rows[0]['failures']==0,(stem,p.returncode,rows[:3]);uniquechars+=rows[0]['characters']
   verification.append(dict(packet=signature,start=start,queries=len(subset),characters=rows[0]['characters'],input=pin(inp),output=pin(out),seconds=time.monotonic()-began,failures=0))
  clock('recount_packet_complete',packet=signature,distinct_prefix_keyword_pairs=len(items))
 # Authenticate every original seal again without exposing any additional input.
 for z in read(R/'PINS1043.json')['files']:check(z)
 write(G/'PREFIX_VERIFICATIONS1043.json',verification)
 scorecalls=[json.loads(s)for s in(G/'SCORE_CALLS1043.jsonl').read_text().splitlines()]if(G/'SCORE_CALLS1043.jsonl').exists()else[]
 for c in scorecalls:
  check(c['input']);check(c['output']);assert len(Path(c['input']['path']).read_text().splitlines())==len(Path(c['output']['path']).read_text().splitlines())==c['contexts']
 controls=full_controls(exe)if(R/'REPLAY_OUTPUT_SEAL1043.json').exists()else[]
 write(R/'RECOUNT1043.json',dict(status='PASS',growth_calls=len(calls),stage1_calls=sum(c['name'].startswith('control_')for c in calls),replay_calls=sum(not c['name'].startswith('control_')for c in calls),calls=census,emitted_prefix_occurrences=occurrences,emitted_body_character_occurrences=characters,distinct_prefix_keyword_reencryptions=distinct,distinct_prefix_body_characters_reencrypted=uniquechars,physical_batches=len(verification),physical_consumer_native_calls=len(verification)+len(controls),physical_failures=0,census=pin(G/'CENSUS1043.json'),physical_receipts=pin(G/'PREFIX_VERIFICATIONS1043.json'),full_key_controls=controls,null_controls=null_controls(),score_only_calls=dict(control_hook_calls=2,control_evaluator_calls=2,anatomy_evaluator_calls=len(scorecalls),anatomy_contexts=sum(c['contexts']for c in scorecalls)),all_initial_pins_unchanged=True,scope='Every reported prefix occurrence authenticated and linked to independent physical re-encryption after deduplication. Each witness constructs a complete83-symbol naming and exactly reproduces every emitted prefix character. This does not claim all keywords were enumerated or any complete nine-message puzzle text recovered.',gate_calls=0,eye_calls=0))
 clock('recount_complete',growth_calls=len(calls),prefix_occurrences=occurrences,distinct_reencryptions=distinct)
if __name__=='__main__':main()
