"""Independent saved-call census and complete-naming prefix re-encryption."""
from gq1043_common import *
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
  fronts=0;count=0;chars=0;tested=0;last=None
  for row in map(json.loads,Path(c['output']['path']).read_text().splitlines()):
   if row['type']=='summary':last=row;continue
   assert row['type']=='frontier';step=row['step'];assert step==fronts;fronts+=1
   assert row['bodies']==ev[step]['bodies']and row['position']==ev[step]['position']and row['complete_depth']==min(ll[step+1]);assert len(row['prefixes'])==row['retained']
   codes=[];scores=[]
   for code,score,nwords,word in row['prefixes']:
    assert len(code)==step+1 and 0<=word<d['a']**2 and nwords>0;codes.append(code);scores.append(score);count+=1;chars+=sum(ll[step+1])
   assert len(set(codes))==len(codes);assert list(zip(codes,scores))==sorted(zip(codes,scores),key=lambda z:(-z[1],z[0]));tested+=row['tested_candidates']
  assert last==c['summary']and last['keys']==0 and last['steps']==fronts
  occurrences+=count;characters+=chars
  census.append(dict(name=c['name'],settings=settings,frontiers=fronts,emitted_prefix_occurrences=count,emitted_body_characters=chars,tested_language_candidates=tested,summary=last,extension_tests_per_second=last['extension_tests']/last['seconds'],seals=True,packet_signature=signature))
 write(G/'CENSUS1043.json',census);clock('recount_census_complete',calls=len(calls),prefix_occurrences=occurrences)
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
 write(R/'RECOUNT1043.json',dict(status='PASS',growth_calls=len(calls),stage1_calls=sum(c['name'].startswith('control_')for c in calls),replay_calls=sum(not c['name'].startswith('control_')for c in calls),calls=census,emitted_prefix_occurrences=occurrences,emitted_body_character_occurrences=characters,distinct_prefix_keyword_reencryptions=distinct,distinct_prefix_body_characters_reencrypted=uniquechars,physical_batches=len(verification),physical_failures=0,census=pin(G/'CENSUS1043.json'),physical_receipts=pin(G/'PREFIX_VERIFICATIONS1043.json'),all_initial_pins_unchanged=True,scope='Every reported prefix occurrence authenticated and linked to independent physical re-encryption after deduplication. Each witness constructs a complete83-symbol naming and exactly reproduces every emitted prefix character. This does not claim all keywords were enumerated or any complete nine-message puzzle text recovered.',gate_calls=0,eye_calls=0))
 clock('recount_complete',growth_calls=len(calls),prefix_occurrences=occurrences,distinct_reencryptions=distinct)
if __name__=='__main__':main()
