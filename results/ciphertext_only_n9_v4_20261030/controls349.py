"""Exact conditional v2/v4 control: integer leaf terms, Python Fraction masses.

The v2 search is read-only; a test-only macro records the chosen effective
action at every complete leaf. No floating-point mass enters the comparison.
"""
import collections,copy,itertools,json,random,subprocess,time
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,history,digest
from experiment349 import plant
from solver270 import legal,physical

HARNESS=r'''
int main(int argc,char**argv){
 ifstream in(argv[1]);ofstream out(argv[2]);int mode=stoi(argv[3]);
 in>>n>>a>>f>>m;L=0;for(auto& row:ct){int z;in>>z;L+=z;row.resize(z);for(int& x:row)in>>x;}
 S.resize(n);read.resize(a);F.resize(f);for(int& x:S)in>>x;for(int& x:read)in>>x;for(int& x:F)in>>x;
 inside.assign(n,false);for(int x:F)inside[x]=true;
 auto dom=make_domain();domain=&dom;allowed.assign(a,{});normal.assign(a,0);chosen.assign(a,-1);
 for(int j=0;j<a;j++)for(int k=0;k<int(domain->size());k++){
  const auto& op=(*domain)[k];bool ok=true;for(int r:read)if(S[op.t[r]]==read[j]){ok=false;break;}
  if(ok){allowed[j].push_back(k);normal[j]+=op.mass;}
 }
 SET_ORDER
 State st;for(auto& d:st.d)for(int x=0;x<n;x++)d[x]=x;extend(st,1);
 for(auto& [text,terms]:exact_terms)for(auto& [v,count]:terms)out<<text<<'\t'<<join(v)<<'\t'<<count<<'\n';
 #ifdef ASSERT_NOGOOD
 cerr<<"{\"nogoods_checked\":"<<nogood_checks<<",\"brute_assignments\":"<<brute_assignments<<"}\n";
 #endif
}
'''

def build():
    save('STAGE1_PROTOCOL.json',dict(checkpoint=clock('stage1_protocol'),
        planned_comparisons=96,failing_case_additional=1,
        new_cases='32 N7 and 32 N9, each three body orders; namespaces349000000..031 /349000100..131',
        exact_mass='Integer leaf multiplicities times exact Fraction effective-action recipe mass divided by exact no-double normalizers; no Float64/tolerance comparison',
        assertions='64 small random supplied/perturbed bases, N4/N5 A2 M1/M2; every returned nogood brute-forced from reset with only its cited assignments pinned',
        rule='Any mismatch stops all further research: FAILED CONTROL v4',
        N7_validation='Moved into Stage1 to reserve Stage2 70-minute budget for32x120s native search'))
    old=REPO/'results/ciphertext_only_n9_v3_20261029/search289.cpp'
    src=old.read_text().split('int main(')[0]
    src=src.replace('struct Local {','map<string,map<Vec,uint64_t>> exact_terms;\nstruct Local {')
    src=src.replace('auto& c=local[text];c.mass+=weight;','++exact_terms[text][chosen];auto& c=local[text];c.mass+=weight;')
    for name,source,order,flags in [
        ('v2',src,'',[]),
        ('v4',(ROOT/'search349.cpp').read_text().split('int main(')[0],'prepare_order(mode);',['-DCONTROL_EXACT']),
        ('assert',(ROOT/'search349.cpp').read_text().split('int main(')[0],'prepare_order(mode);',['-DCONTROL_EXACT','-DASSERT_NOGOOD'])]:
        path=ROOT/f'generated/control_{name}.cpp';path.write_text(source+HARNESS.replace('SET_ORDER',order))
        subprocess.run(['clang++','-O3','-std=c++17',*flags,str(path),'-o',str(path.with_suffix(''))],check=True)
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'search349.cpp'),'-o',str(ROOT/'generated/search349')],check=True)
    save('BUILD.json',dict(source=digest(ROOT/'search349.cpp'),v2_source=digest(old),checkpoint=clock('build_checkpoint')))

def exact_domain(n,f,m,F):
    c=Q(7836693,500000000);inside=set(F);pairs=list(itertools.combinations(range(n),2));out=collections.defaultdict(Q)
    def w(x,y):
        return c/n*(Q(1,f)+Q(1,n-f)) if (x in inside)!=(y in inside) else (1-c)*Q(2,n)/((f if x in inside else n-f)-1)
    for recipe in itertools.product(pairs,repeat=m):
        t=list(range(n));mass=Q(1)
        for x,y in recipe:t[x],t[y]=t[y],t[x];mass*=w(x,y)
        out[tuple(t)]+=mass
    assert sum(out.values())==1
    return sorted(out.items())

def make_input(packet,key,stem):
    p=packet['params'];path=ROOT/f'generated/{stem}.input'
    path.write_text(' '.join(map(str,[p['n'],p['a'],p['f'],p['m']]))+'\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in packet['ciphertext'])+'\n'+' '.join(map(str,[*key['S'],*key['read'],*key['F']]))+'\n')
    return path

def evaluate(path,packet,key,version,mode):
    target=path.with_suffix(f'.{version}_{mode}.tsv')
    child=subprocess.run([str(ROOT/f'generated/control_{version}'),str(path),str(target),str(mode)],capture_output=True,text=True,check=True,timeout=90)
    p=packet['params'];dom=exact_domain(p['n'],p['f'],p['m'],key['F'])
    normal=[sum(w for t,w in dom if all(key['S'][t[r]]!=key['read'][j] for r in key['read'])) for j in range(p['a'])]
    assert all(normal)
    result={};terms={}
    for line in target.read_text().splitlines():
        text,vec,count=line.split('\t');vec=tuple(map(int,vec.split(',')));count=int(count);weight=Q(count)
        for j,k in enumerate(vec):
            if k>=0:weight*=dom[k][1]/normal[j]
        mass,hits=result.get(text,(Q(0),0));result[text]=(mass+weight,hits+count);terms[text,vec]=count
    return result,terms,json.loads(child.stderr) if child.stderr else {},target

def compare(packet,key,stem,modes=(0,1,2),assertions=False):
    path=make_input(packet,key,stem);reference,terms,_,refpath=evaluate(path,packet,key,'v2',0);rows=[]
    for mode in modes:
        found,ft,stats,target=evaluate(path,packet,key,'assert' if assertions else 'v4',mode)
        if found!=reference:
            delta=[dict(class_text=t,expected=str(reference.get(t)),actual=str(found.get(t))) for t in reference.keys()|found.keys() if reference.get(t)!=found.get(t)]
            save('FAILED_CONTROL.json',dict(status='FAILED CONTROL v4',stem=stem,mode=mode,differences=delta,reference=digest(refpath),actual=digest(target),checkpoint=clock('failed_control')))
            raise AssertionError((stem,mode,'exact class/leaf/Fraction mass mismatch'))
        rows.append(dict(stem=stem,mode=mode,classes=len(found),leaves=sum(h for w,h in found.values()),exact_fraction_mass_equal=True,leaf_term_multiplicities_equal=terms==ft,input_sha256=digest(path),v2_sha256=digest(refpath),v4_sha256=digest(target),**stats))
    return rows

def cases():
    rows=[]
    # Binding historical witness first.
    plant(9,316100002)
    packet=json.loads((ROOT/'generated/solver/packet316100002.input.json').read_text());key=json.loads((ROOT/'generated/evaluator/packet316100002.answer.json').read_text())['key']
    key=copy.deepcopy(key);key['S'][0],key['S'][1]=key['S'][1],key['S'][0]
    rows+=compare(packet,key,'historical_failure',(1,));assert rows[-1]['classes']==4 and rows[-1]['leaves']==13
    for tag in [*range(289100000,289100008),*range(316100000,316100008)]:
        plant(9,tag);packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text());base=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())['key']
        for perturb in (0,1):
            key=copy.deepcopy(base)
            if perturb:key['S'][0],key['S'][1]=key['S'][1],key['S'][0]
            rows+=compare(packet,key,f'planned{tag}_{perturb}')
    save('PLANNED_COMPARISONS.json',dict(status='PASS',checks=len(rows),rows=rows,checkpoint=clock('planned_comparisons_checkpoint')))
    fresh=[]
    for n,base in [(7,349000000),(9,349000100)]:
        for i in range(32):
            tag=base+i;plant(n,tag);packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text());key=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())['key']
            if i%2:key['S'][0],key['S'][1]=key['S'][1],key['S'][0]
            fresh+=compare(packet,key,f'fresh{tag}')
    save('FRESH_COMPARISONS.json',dict(status='PASS',checks=len(fresh),rows=fresh,checkpoint=clock('fresh_comparisons_checkpoint')))
    small=[];rng=random.Random(349000900)
    for i in range(64):
        n=4+i%2;a=2;f=2;m=1+(i//2)%2;F=list(range(f));dom=exact_domain(n,f,m,F);read=[0,1]
        while True:
            S=list(range(n));rng.shuffle(S)
            allowed=[[k for k,(t,w) in enumerate(dom) if all(S[t[r]]!=read[j] for r in read)] for j in range(a)]
            if all(allowed):break
        ops=[dom[rng.choice(ks)][0] for ks in allowed];ct=[]
        for b in range(9):
            d=list(range(n));row=[]
            for z in range(4+i%4):
                j=rng.randrange(a);row.append(d[read[j]]);d=[d[S[ops[j][x]]] for x in range(n)]
            ct.append(row)
        if i%3==0:ct[-1][-1]=(ct[-1][-1]+1)%n
        packet=dict(params=dict(n=n,a=a,f=f,m=m),ciphertext=ct);key=dict(S=S,read=read,F=F)
        small+=compare(packet,key,f'small{i}',assertions=True)
    save('NOGOOD_ASSERTIONS.json',dict(status='PASS',cases=64,checks=len(small),unique_nogoods_checked=sum(r['nogoods_checked'] for r in small),brute_assignments=sum(r['brute_assignments'] for r in small),rows=small,checkpoint=clock('nogood_assertions_checkpoint')))
    save('CONDITIONAL_ACTION_CHECK.json',dict(status='PASS',planned_checks=96,historical_failure=1,fresh_checks=len(fresh),small_checks=len(small),exact_fraction_equality=True,checkpoint=clock('exact_control_checkpoint')))

def model_controls():
    from solver_single349 import search
    oracle=history();rows=[]
    for n,tags in [(7,range(197450000,197450008)),(9,range(316100000,316100008))]:
        for i,tag in enumerate(tags):
            plant(n,tag);packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text());answer=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text());key=answer['key'];text=answer['plaintext']
            assert legal(key) and oracle.old.decode(key,packet['ciphertext'])==text and physical(key,text)==packet['ciphertext']
            bad=copy.deepcopy(key);bad['actions'][0][0]=(bad['actions'][0][0]+1)%n
            assert not legal(bad) and physical(bad,text) is None
            stats,keys=search(packet,f'pilot{tag}',2,349060000+n*100+i,True)
            assert len(keys)>=2 and keys[0]!=keys[1] and all(legal(k) for k in keys)
            assert any(physical(k,text)!=packet['ciphertext'] for k in keys)
            rows.append(dict(tag=tag,N=n,supplied_key_decode_and_reencrypt=True,one_symbol_corruption_detected=True,valid_wrong_key_mismatch_detected=True,distinct_legal_keys=2,pilot=stats))
    save('CONTROLS.json',dict(status='PASS',rows=rows,checkpoint=clock('model_controls_checkpoint')))

if __name__=='__main__':
    clock('stage1_before');build();cases();model_controls()
