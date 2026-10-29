"""Construct v3 by preserving v2 base/action priors and replacing exact DFS only."""
from common import ROOT,save,digest,clock

DFS=r'''
Vec bodyorder;array<Vec,3> bodyorders;
uint64_t backjumps=0,endpoint_tests=0,order_restarts=0;
void prepare_order(int mode){
 if(bodyorders[0].empty()){
  bodyorders[0].resize(9);iota(bodyorders[0].begin(),bodyorders[0].end(),0);
  bodyorders[1]=bodyorders[0];array<int,9> distinct{};
  for(int b=0;b<9;b++)distinct[b]=set<int>(ct[b].begin(),ct[b].end()).size();
  stable_sort(bodyorders[1].begin(),bodyorders[1].end(),[&](int x,int y){
   if(distinct[x]!=distinct[y])return distinct[x]>distinct[y];return ct[x].size()>ct[y].size();});
  bodyorders[2]=bodyorders[1];reverse(bodyorders[2].begin(),bodyorders[2].end());
 }
 bodyorder=bodyorders[mode%3];++order_restarts;
}
bool advance(State& st,int& unknown,unsigned& conflict){
 array<int,MAXN> blocked{};
 for(int b:bodyorder){
  auto& d=st.d[b];
  while(st.at[b]<int(ct[b].size())){
   int letter=0;while(letter<a&&d[read[letter]]!=ct[b][st.at[b]])letter++;
   if(letter==a){progress(st);conflict=st.deps[b]|(1u<<a);return false;}
   if(chosen[letter]<0){blocked[letter]++;break;}
   st.text[b]+=char('0'+letter);auto old=d;const auto& t=(*domain)[chosen[letter]].t;
   for(int j=0;j<n;j++)d[j]=old[S[t[j]]];st.deps[b]|=1u<<letter;++st.at[b];
  }
 }
 progress(st);unknown=-1;
 for(int j=0;j<a;j++)if(blocked[j]&&(unknown<0||blocked[j]>blocked[unknown]))unknown=j;
 return true;
}
bool endpoint(const State& st,int letter,const Option& op,unsigned& conflict){
 ++endpoint_tests;
 for(int b:bodyorder){
  int at=st.at[b];if(at>=int(ct[b].size())-1)continue;
  const auto& d=st.d[b];if(d[read[letter]]!=ct[b][at])continue;
  bool ok=false;for(int r:read)if(d[S[op.t[r]]]==ct[b][at+1]){ok=true;break;}
  if(!ok){conflict=st.deps[b]|(1u<<a);return false;}
 }
 return true;
}
// Return0 if any complete extension exists; otherwise a sufficient nogood
// over action variables. The permanent base bit a is never backtracked here.
unsigned extend(State st,long double weight){
 ++nodes;int letter;unsigned why=0;const unsigned base=1u<<a;
 if(!advance(st,letter,why))return why;
 if(letter<0){
  string text;array<int,MAXN> names;names.fill(-1);int used=0;
  for(auto& row:st.text)for(char v:row){int x=v-'0';if(names[x]<0)names[x]=used++;text+=char('0'+names[x]);}
  auto& c=local[text];c.mass+=weight;++c.leaves;++leaves;
  if(n==7){
   int crossing=0,nf=0,ng=0;for(int r:read){int inv=find(S.begin(),S.end(),r)-S.begin();crossing+=!inside[inv];}
   for(int j=0;j<a;j++){
    int inv=find(S.begin(),S.end(),read[j])-S.begin();if(inside[inv])continue;
    const auto& ps=(*domain)[chosen[j]].pairs;nf+=inside[ps[0]]&&inside[ps[1]];ng+=!inside[ps[0]]&&!inside[ps[1]];
   }
   ++c.coefficients[crossing*100+nf*10+ng];
  }
  if(c.representative.empty()){
   Vec unused;for(int j=0;j<a;j++)if(chosen[j]<0){unused.push_back(j);chosen[j]=allowed[j].front();}
   c.representative=representation();for(int j:unused)chosen[j]=-1;
  }return 0;
 }
 array<int,MAXN> blocked{};
 for(int b:bodyorder)if(st.at[b]<int(ct[b].size()))
  for(int j=0;j<a;j++)if(chosen[j]<0&&st.d[b][read[j]]==ct[b][st.at[b]])blocked[j]++;
 Vec options;int selected=-1;
 for(int j=0;j<a;j++)if(blocked[j]){
  Vec possible;unsigned rejected=base;
  for(int k:allowed[j]){unsigned fail=0;if(endpoint(st,j,(*domain)[k],fail))possible.push_back(k);else rejected|=fail;}
  if(possible.empty())return rejected;
  if(selected<0||possible.size()<options.size()||(possible.size()==options.size()&&blocked[j]>blocked[selected])){selected=j;options=move(possible);}
 }
 letter=selected;bool any=false;unsigned conflicts=base;
 for(int k:options){
  chosen[letter]=k;unsigned fail=extend(st,weight*(*domain)[k].mass/normal[letter]);chosen[letter]=-1;
  if(!fail){any=true;continue;}
  if(!(fail&(1u<<letter))&&!any){++backjumps;return fail;}
  conflicts|=fail;
 }
 return any?0:((conflicts&~(1u<<letter))|base);
}
'''

def main():
    source=(ROOT/'search289.cpp').read_text()
    source=source.replace('array<int,9> at{}; array<string,9> text;', 'array<int,9> at{}; array<unsigned,9> deps{}; array<string,9> text;')
    source=source[:source.index('bool advance(')]+DFS+'\n'+source[source.index('vector<Option> make_domain()'):]
    source=source.replace('while(chrono::duration<double>(Clock::now()-start).count()<cap){','prepare_order(seed%3);\n while(chrono::duration<double>(Clock::now()-start).count()<cap){\n  if((draws&4095)==0)prepare_order((seed+draws/4096)%3);')
    needle=r'<<",\"conditional_mass_estimate\":"'
    replacement=r'<<",\"conflict_backjumps\":"<<backjumps<<",\"endpoint_tests\":"<<endpoint_tests<<",\"body_order_restarts\":"<<order_restarts<<",\"conditional_mass_estimate\":"'
    assert needle in source;source=source.replace(needle,replacement)
    (ROOT/'search316.cpp').write_text(source)
    single=(ROOT/'solver289.py').read_text().replace("ROOT/'generated/search289'","ROOT/'generated/search316'")
    (ROOT/'solver_single316.py').write_text(single)
    save('BUILD.json',dict(conditional_DFS_replaced=True,base_and_action_prior_unchanged=True,action_domain_sha256=digest_text(source[source.index('vector<Option> make_domain()'):source.index('int main(')]),source_sha256=digest(ROOT/'search316.cpp'),checkpoint=clock('v3_source_built')))

def digest_text(s):
    import hashlib
    return hashlib.sha256(s.encode()).hexdigest()

if __name__=='__main__':main()
