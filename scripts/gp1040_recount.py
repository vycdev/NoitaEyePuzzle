"""Independent physical prefix re-encryption and saved-call census."""
from gp1040_common import *
def build_verifier():
    source=(ROOT/'scripts/m76_1025_oracle.cpp').read_text().split('int main(')[0]
    source=source.replace(' }return true;',''' }
 // Complete the partial bijective naming, then independently emit each supplied
 // prefix using glyph->site positions. This certifies a legal prefix key, not a
 // completed full-message key for an unobserved suffix.
 vector<int> free;for(int site=0;site<n;site++)if(used[site]<0)free.push_back(site);
 int next=0;for(int glyph=0;glyph<n;glyph++)if(q[glyph]<0)q[glyph]=free[next++];
 for(int j=0;j<m;j++){
  int positions[83];copy(q,q+n,positions);
  for(size_t p=0;p<crib[j].size();p++){
   int l=crib[j][p],glyph=find(positions,positions+n,readers[l])-positions;
   if(glyph!=cipher[j][p])return false;
   for(int g=0;g<n;g++)positions[g]=destinations[word][l][positions[g]];
  }
 }return true;''')
    source+='''
int main(){double cap;int width,kind;if(!(cin>>n>>a>>m>>cap>>width>>depth>>kind))return 2;
 cipher.resize(m);known.resize(m);for(int j=0;j<m;j++){int ll,cl;cin>>ll>>cl;cipher[j].resize(ll);known[j].resize(cl);for(int&v:cipher[j])cin>>v;for(int&v:known[j])cin>>v;}
 for(int l=0;l<a;l++)readers.push_back(n==83&&a==27?3*l:n*l/a);
 for(int x=0;x<a;x++)for(int k=0;k<a;k++)destinations.push_back(build(x,k));
 vector<pair<int,vector<int>>> ev;
 for(int p=0;p<depth;p++){vector<vector<int>> groups;for(int j=0;j<m;j++){int g=-1;for(int i=0;i<int(groups.size());i++)if(equal(cipher[j].begin(),cipher[j].begin()+p+1,cipher[groups[i][0]].begin())){g=i;break;}if(g<0)groups.push_back({j});else groups[g].push_back(j);}for(auto v:groups)ev.push_back({p,v});}
 uint64_t count=0,failures=0,characters=0;string code;int word;
 while(cin>>code>>word){if(code=="-")code.clear();if((code!="@"&&code.size()>ev.size())||word<0||word>=a*a)return 3;
  vector<vector<int>> crib(m);if(code=="@"){crib=known;for(auto&v:crib)characters+=v.size();}else for(size_t k=0;k<code.size();k++)for(int j:ev[k].second){crib[j].push_back(code[k]-97);characters++;}
  if(!legal(crib,word)){failures++;if(failures<5)cout<<"{\\"failure\\":"<<count<<"}\\n";}count++;
 }
 cout<<"{\\"witnesses\\":"<<count<<",\\"characters_reencrypted\\":"<<characters<<",\\"failures\\":"<<failures<<"}\\n";return failures?1:0;
}
'''
    (ROOT/'scripts/gp1040_verify.cpp').write_text(source)
    subprocess.run(['clang++','-std=c++17','-O3',str(ROOT/'scripts/gp1040_verify.cpp'),'-o',str(G/'verify')],check=True)
    return pin(G/'verify')
def independent_nulls():
    rows=[]
    for case in read(R/'PLANTS1040.json')['cases']:
        parent=read(case['input']['path'])['ct'];child=read(case['null']['path'])['ct'];cert=read(case['null_certificate']['path']);flat=sum(parent,[]);cf=sum(child,[])
        def pattern(seq):
            seen={};return[seen.setdefault(x,len(seen))for x in seq]
        checks=dict(histograms=all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,child)),forks=all(lcp(parent[i],parent[j])==lcp(child[i],child[j])==target_lcp(i,j)for i,j in itertools.combinations(range(9),2)),e1_w1_mask=[x==y for x,y in zip(parent[0],parent[1])]==[x==y for x,y in zip(child[0],child[1])],no_doubles=all(x!=y for row in child for x,y in zip(row,row[1:])),fixed_borders=all(not v or x==y for v,x,y in zip(cert['fixed'],flat,cf)),protected_permutation=all(not v or y==cert['permutation'][x]for v,x,y in zip(cert['mask'],flat,cf)),isomorph_blocks=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])and len(child[h['i']][h['s']:h['t']])-len(set(child[h['i']][h['s']:h['t']]))==h['rich']and sum(x==y for x,y in zip(child[h['i']][h['s']:h['t']],child[h['j']][h['u']:h['v']]))==h['literal']for h in cert['blocks']),changed=sum(x!=y for x,y in zip(flat,cf))>=30)
        free=[p for p in range(1027)if not cert['fixed'][p]and not cert['mask'][p]];checks['changed_free']=sum(flat[p]!=cf[p]for p in free)>=max(1,len(free)//10)
        assert all(checks.values()),checks;rows.append(dict(case=case['case'],checks=checks))
    return rows
def main():
    clock('recount_start');binary=build_verifier();calls=[json.loads(s)for s in(G/'CALLS1040.jsonl').read_text().splitlines()]if(G/'CALLS1040.jsonl').exists()else[]
    assert len({c['name']for c in calls})==len(calls);receipts=[];prefixes=chars=0
    protocols=[]
    for n in ['REPLAY_PROTOCOL1040.json','PILOT_PROTOCOL1040.json']:
        if(R/n).exists():protocols+=read(R/n).get('calls',[])
    for c in calls:
        for key in ['input','output','binary','model']:assert sha(c[key]['path'])==c[key]['sha256']
        if c['kind']!=0:continue
        d=read(next(p['path']for p in protocols if p['name']==c['name']));ev=events(d['ct']);ip=G/f'inputs/recount_{c["name"]}.in';op=G/f'outputs/recount_{c["name"]}.jsonl';count=0;frontierrows=0;last=None
        with ip.open('w')as f:
            f.write(encode(d,cap=180,kind=5))
            with Path(c['output']['path']).open()as stream:
                for line in stream:
                    row=json.loads(line)
                    if row['type']=='summary':last=row;continue
                    assert row['type']=='frontier';frontierrows+=1;assert row['retained']==len(row['prefixes'])<=8192
                    assert row['step']==frontierrows-1 and row['bodies']==ev[row['step']]['bodies']
                    assert row['prefixes']==sorted(row['prefixes'],key=lambda p:(-p[1],p[0]))
                    for p in row['prefixes']:
                        assert len(p[0])==row['step']+1 and p[2]>0
                        f.write(p[0]+' '+str(p[3])+'\n');count+=1
        assert last==c['summary']and last['steps']==frontierrows and last['keys']==0
        clock('before_reencrypt_call',name=c['name'],prefixes=count)
        began=time.monotonic()
        with ip.open()as f,op.open('w')as o:p=subprocess.run([str(G/'verify')],stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=180)
        result=read(op);assert p.returncode==0 and result['failures']==0 and result['witnesses']==count,(c['name'],result,p.stderr.decode())
        prefixes+=count;chars+=result['characters_reencrypted'];receipts.append(dict(name=c['name'],reported_prefixes=count,summary=last,physical=result,input=pin(ip),output=pin(op),seconds=time.monotonic()-began))
    plant_controls=[]
    if(R/'PLANTS1040.json').exists():
        from gp1040_sources import normalize
        import unicodedata
        bodies={}
        for case in read(R/'PLANTS1040.json')['cases']:
            d=read(case['input']['path']);answer=read(case['answer']['path']);a=d['a']
            assert sorted(answer['q'])==list(range(83))and answer['w'][2:]==[0,0]
            assert physical(83,a,answer['w'],answer['q'],text=answer['text'])[1]==d['ct']
            for source in case['source']['sources']:
                j=source['body'];assembled=''
                for segment in source['segments']:
                    bid=segment['book']
                    if bid not in bodies:
                        raw=(G/f'books/pg{bid}.txt').read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw).end();hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw).start();bodies[bid]=raw[lo:hi]
                    assert len(assembled)==segment['start']
                    # Independent provenance extraction from punctuation-preserving source.
                    tail=unicodedata.normalize('NFC',bodies[bid][segment['offset']:segment['offset']+1800].lower());tail=re.sub(r'\s+',' ',''.join(c for c in tail if c in ABC[a]or c.isspace())).strip()
                    assembled+=tail[:segment['length']]
                assert assembled==''.join(ABC[a][c]for c in answer['text'][j])
                if source['join']:
                    join=source['join'];assert assembled[join['position']-1]==' 'and join['position']in[20,24]
            label=Path(case['input']['path']).stem
            full=dict(d,cr=answer['text']);ip=G/f'inputs/fullplant_reencrypt_{label}.in';op=G/f'outputs/fullplant_reencrypt_{label}.json'
            ip.write_text(encode(full,cap=30,kind=5,depth=0)+'@ '+str(answer['w'][0]*a+answer['w'][1])+'\n')
            with ip.open()as f,op.open('w')as o:subprocess.run([str(G/'verify')],stdin=f,stdout=o,check=True,timeout=30)
            got=read(op);assert got==dict(witnesses=1,characters_reencrypted=1027,failures=0)
            plant_controls.append(dict(case=case['case'],source_provenance_exact=True,full_supplied_key_reencryption=True,characters=1027,input=pin(ip),output=pin(op)))
            with(G/'PHYSICAL_CALLS1040.jsonl').open('a')as ledger:ledger.write(json.dumps(plant_controls[-1])+'\n')
    for p in read(R/'PINS1040.json')['files']:assert sha(p['path'])==p['sha256']
    nulls=independent_nulls()if(R/'PLANTS1040.json').exists()else[]
    physical_history=[json.loads(s)for s in(G/'PHYSICAL_CALLS1040.jsonl').read_text().splitlines()]
    for c in physical_history:
        assert sha(c['input']['path'])==c['input']['sha256']and sha(c['output']['path'])==c['output']['sha256']
    write(R/'RECOUNT1040.json',dict(status='PASS',growth_native_calls=len(calls),growth_calls=sum(c['kind']==0 for c in calls),growth_control_calls=sum(c['kind']!=0 for c in calls),physical_prefix_reencryption_calls=len(receipts),prefix_occurrences=prefixes,prefix_characters_reencrypted=chars,failures=0,calls=receipts,nulls=nulls,verifier=binary,pins_unchanged=True,plant_controls=plant_controls,full_supplied_key_reencryption_native_calls=len(physical_history),retained_development_physical_calls=len(physical_history)-len(plant_controls),all_physical_history=physical_history,full_plant_characters_reencrypted=sum(p['characters']for p in plant_controls),prior_training_native_calls=4,prior_heldout_evaluation_native_calls=4,null_construction_ffi_calls=8,isomorph_discovery_ffi_calls=8,complete_recovered_keys=0,complete_recovered_readable_messages=0,eye_calls=0,scope='No growth calls or emitted prefixes exist after PRIOR_NO_GAIN. The zero-prefix audit is vacuous and earns no decoder credit. Four current and four preserved development supplied-key physical controls each re-encrypt1027characters. Both plant versions and all8null/discovery kernel calls retained. Prior4train/4evaluationcalls include the preserved invalid-development and corrected fresh-sentence tests, authenticated in their versioned receipts.'))
    clock('recount_complete',calls=len(calls),prefixes=prefixes,characters=chars)
if __name__=='__main__':main()
