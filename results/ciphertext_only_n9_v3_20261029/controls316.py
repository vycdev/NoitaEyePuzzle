"""Required model controls and conditional-action exhaustive v2/v3 comparison."""
import copy,json,subprocess
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,history,digest
from experiment316 import plant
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
 out<<setprecision(23);for(auto& [text,c]:local)out<<text<<'\t'<<c.mass<<'\t'<<c.leaves<<'\n';
}
'''

def fixed_comparison():
    rows=[]
    for version in ('289','316'):
        source=(ROOT/f'search{version}.cpp').read_text();source=source[:source.index('int main(')]
        harness=HARNESS.replace('SET_ORDER','prepare_order(mode);' if version=='316' else '')
        path=ROOT/f'generated/conditional{version}.cpp';path.write_text(source+harness)
        subprocess.run(['clang++','-O3','-std=c++17',str(path),'-o',str(ROOT/f'generated/conditional{version}')],check=True)
    for index,tag in enumerate(list(range(289100000,289100008))+list(range(316100000,316100008))):
        packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text())
        answer=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text());key=answer['key'];p=packet['params']
        for perturb in (False,True):
            ss=key['S'].copy()
            if perturb:ss[0],ss[1]=ss[1],ss[0]
            path=ROOT/f'generated/fixed{index}_{int(perturb)}.input'
            path.write_text(' '.join(map(str,[p['n'],p['a'],p['f'],p['m']]))+'\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in packet['ciphertext'])+'\n'+' '.join(map(str,[*ss,*key['read'],*key['F']]))+'\n')
            reference=None
            for version in ('289','316'):
                for mode in ((0,) if version=='289' else (0,1,2)):
                    target=path.with_suffix(f'.v{version}_{mode}.tsv')
                    subprocess.run([str(ROOT/f'generated/conditional{version}'),str(path),str(target),str(mode)],check=True,timeout=60)
                    data={t:(Q(m),int(h)) for t,m,h in (x.split('\t') for x in target.read_text().splitlines())}
                    if reference is None:reference=data;continue
                    assert data.keys()==reference.keys(),(tag,perturb,mode,'classes')
                    err=max((abs(float(data[t][0]-reference[t][0]))/max(1e-300,float(reference[t][0])) for t in data),default=0.)
                    assert err<2e-12 and all(data[t][1]==reference[t][1] for t in data),(tag,perturb,mode,err)
                    rows.append(dict(tag=tag,perturbation=perturb,mode=mode,classes=len(data),relative_mass_error=err,leaf_counts_match=True))
    save('CONDITIONAL_ACTION_CHECK.json',dict(status='PASS',checks=len(rows),rows=rows,checkpoint=clock('conditional_action_checkpoint')))

def model_controls():
    from solver_single316 import search
    oracle=history();rows=[]
    for n,tags in [(7,range(197450000,197450008)),(9,range(316100000,316100008))]:
        for i,tag in enumerate(tags):
            plant(n,tag);packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text());answer=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())
            key=answer['key'];text=answer['plaintext'];assert legal(key) and oracle.old.decode(key,packet['ciphertext'])==text and physical(key,text)==packet['ciphertext']
            bad=copy.deepcopy(key);bad['actions'][0][0]=(bad['actions'][0][0]+1)%n
            assert not legal(bad) and physical(bad,text) is None
            stats,keys=search(packet,f'pilot{tag}',2,316060000+n*100+i,True)
            assert len(keys)>=2 and keys[0]!=keys[1] and all(legal(k) for k in keys)
            assert any(physical(k,text)!=packet['ciphertext'] for k in keys)
            rows.append(dict(tag=tag,N=n,supplied_key_decode_and_reencrypt=True,one_symbol_corruption_detected=True,valid_wrong_key_mismatch_detected=True,distinct_legal_keys=2,pilot=stats))
    save('CONTROLS.json',dict(status='PASS',rows=rows,checkpoint=clock('model_controls_checkpoint')))

if __name__=='__main__':
    clock('controls_before');model_controls();fixed_comparison()
