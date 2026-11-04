"""Conditional smallest whole-body puzzle scorer, with unchanged exact finish."""
from wm1021_common import *
def main():
    assert (R/'PILOT1021.json').exists(),'Stage2must be sealed and evaluated first'
    pilot=read(R/'PILOT1021.json')
    assert not any(c['qualified']for c in pilot['cells']if c['design']=='REV'),'REVdoes not need this fallback'
    clock('stage3_build_before')
    src=(ROOT/'scripts/wm1021_language.cpp').read_text()
    global_code=r'''
void set_whole_actions(){
 for(int a=0;a<A;a++)copy(pulls[a][keyword[a%4]],pulls[a][keyword[a%4]]+N,action[a]);
 if(!supplied.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((keyword[0]*A+keyword[1])*A+a)*N+p];
}
Evaluation whole_evaluate(const State&root,const array<int,NN>&q){
 Evaluation v;evaluations++;int violations=0,total_distance=0;
 for(int b=0;b<B;b++){
  Body z=root.body[b];
  while(z.pos<(int)ciphertext[b].size()){
   int t=z.pos,origin=q[ciphertext[b][t]],best=-1,dist=N;
   int specified=t<(int)crib[b].size()?crib[b][t]:-1;
   for(int a=0;a<A;a++){
    if(specified>=0&&a!=specified)continue;
    int d=abs(origin-(int)z.deck[reader(a)]);d=min(d,N-d);
    if(d<dist){dist=d;best=a;}
   }
   if(best<0)abort();
   if(dist){v.full=false;violations++;total_distance+=dist;}else v.depth++;
   // Complete the projected body even after a physical mismatch. A projected
   // letter is an objective aid, never a decoded/certified puzzle character.
   advance(z,best);
  }
  v.lp+=z.score;
 }
 v.fitness=v.lp-8.0*violations-.15*total_distance;return v;
}
void whole_global(State root){
 vector<int> labels,sites;
 for(int l=0;l<N;l++)if(root.q[l]<0)labels.push_back(l);
 for(int p=0;p<N;p++)if(root.owner[p]<0)sites.push_back(p);
 for(int j=0;j<4;j++)keyword[j]=domains[j][rng()%domains[j].size()];
 set_whole_actions();keywords_started=1;
 auto q=root.q;shuffle(sites.begin(),sites.end(),rng);
 for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
 auto cur=whole_evaluate(root,q);double best=-1e100;array<int,4> bestword{};
 uniform_real_distribution<double> unit(0,1);uint64_t iterations=0;
 auto finish=[&](){
  State s=root;s.q=q;s.owner.fill(-1);for(int l=0;l<N;l++)s.owner[q[l]]=l;
  int old=arm;arm=0;search(s);arm=old;
 };
 while(!expired()){
  if(cur.fitness>best){best=cur.fitness;best_q=q;best_logp=cur.lp;best_depth=cur.depth;best_fitness=best;copy(keyword,keyword+4,bestword.begin());}
  if(cur.full){finish();if(limited)return;}
  if(labels.size()<2&&domains[0].size()==1&&domains[1].size()==1)break;
  auto nextq=q;array<int,4> oldword;copy(keyword,keyword+4,oldword.begin());
  bool wordmove=labels.size()<2||unit(rng)<.10;
  if(wordmove){int j=rng()%2;keyword[j]=domains[j][rng()%domains[j].size()];set_whole_actions();keywords_started++;}
  else{int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];swap(nextq[x],nextq[y]);}
  auto prop=whole_evaluate(root,nextq);iterations++;
  double phase=(iterations%20000)/20000.0,temp=20*pow(.025,phase);
  if(prop.fitness>=cur.fitness||unit(rng)<exp((prop.fitness-cur.fitness)/temp)){q=nextq;cur=prop;accepted++;}
  else if(wordmove){copy(oldword.begin(),oldword.end(),keyword);set_whole_actions();}
  if(iterations%2000==0){
   shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
   for(int j=0;j<2;j++)keyword[j]=domains[j][rng()%domains[j].size()];set_whole_actions();cur=whole_evaluate(root,q);restarts++;
  }
 }
 // The whole-body objective has no acceptance threshold. Only the exact
 // physical/crib finish can emit a key, including at the best final proposal.
 q=best_q;copy(bestword.begin(),bestword.end(),keyword);set_whole_actions();
 State final=root;final.q=q;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[q[l]]=l;
 int old=arm;arm=0;search(final);arm=old;capped=expired();
}
'''
    src=src.replace('int main(int argc,char**argv){',global_code+'\nint main(int argc,char**argv){')
    needle='init_pulls();began=Clock::now();'
    assert needle in src
    src=src.replace(needle,needle+'\n if(arm==4){whole_global(initial);goto done;}')
    src=src.replace('best_prefix_depth','best_matched_sites')
    path=ROOT/'scripts/wm1021_whole.cpp';path.write_text(src)
    subprocess.run(['clang++','-O3','-std=c++17',str(path),'-o',str(G/'whole')],check=True)
    write(R/'WHOLE_SOLVER1021.json',dict(source_sha256=sha(path),binary_sha256=sha(G/'whole'),design='REV',
        cap=120,keyword_domain='full729/900; keyword changes are proposals in the same chain, not an unbounded first-keyword loop',
        naming='all83!permutations; two-site swaps',objective='Original-order whole-body frozen1013logP -8*physical-site mismatches -.15*total cyclic chart distance; supplied crib letters forced in projection',
        pruning='No objective-time prefix cutoff. Every projected body is completed and inverted. Exact1013finish alone emits complete physical keys.',
        projection_warning='Projected objective text is not a decryption; best_matched_sites is not a contiguous decoded prefix.',
        proposals='10%keyword,90%naming; geometric20to.5reheat20000; fresh naming/keyword restart2000; fixed task seeds',
        controls='12complete reduced exact-finish sets plus2full supplied-key whole-body controls and three interpretation faults before pilot',
        positives=4,wrong_parameters=4,strong_nulls=4,owner_gate_credit=False))
    clock('stage3_build_checkpoint')
if __name__=='__main__':main()
