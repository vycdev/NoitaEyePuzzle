"""Build owned clock-shared native CSP from the pinned 970 physical propagator."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'scripts/sact970_solver.cpp').read_text()
s=s.replace('// Step970 structured-action fork of the preserved step965 diagnostic snapshot.','// Step975 clock-only TIED_ONE solver; physical propagation derived from pinned970.')
s=s.replace('struct Solver{','''struct Aux{int type;vector<int> ids,coef;int rhs;};
struct Solver{
 vector<Aux> aux;vector<vector<int>> auxadj;
 vector<vector<int>> pid,sid;vector<int> classes;vector<array<int,2>> neq;
 vector<int> pvar,svar;int extraStart,totalVars,auxBase;uint64_t auxCalls=0;
 Mask small=(Mask(1)<<27)-1;
 uint32_t rot27(uint32_t x,int k){k=(k%27+27)%27;return k?((x<<k)|(x>>(27-k)))&((1u<<27)-1):x;}
 uint32_t sums(uint32_t x,uint32_t y){uint32_t z=0;while(x){int j=__builtin_ctz(x);x&=x-1;z|=rot27(y,j);}return z;}
 uint32_t imagecoef(Mask d,int c){uint32_t r=0;while(d){int j=first(d);d&=d-1;r|=1u<<((j*c)%27);}return r;}
 bool auxiliary(int k){
  auxCalls++;auto &a=aux[k];
  if(a.type==0){int pos=a.ids[0],ix=a.ids[1];Mask keep=0,sites=0,js=dom[ix];
   while(js){int j=first(js);js&=js-1;Mask d=dom[pos]&dom[B[j]];if(d){keep|=bit(j);sites|=d;}}
   if(!narrow(ix,keep)||!narrow(pos,sites))return false;
   if(pop(dom[ix])==1&&!narrow(B[first(dom[ix])],dom[pos]))return false;
   return true;
  }
  if(a.type==2){int x=a.ids[0],y=a.ids[1];
   if(pop(dom[x])==1&&!narrow(y,~dom[x]))return false;
   if(pop(dom[y])==1&&!narrow(x,~dom[y]))return false;return true;
  }
  int n=a.ids.size();vector<uint32_t> pre(n+1,1),post(n+1,1),im(n);
  for(int i=0;i<n;i++)im[i]=imagecoef(dom[a.ids[i]],a.coef[i]);
  for(int i=0;i<n;i++)pre[i+1]=sums(pre[i],im[i]);
  if(!(pre[n]&(1u<<a.rhs)))return false;
  for(int i=n-1;i>=0;i--)post[i]=sums(post[i+1],im[i]);
  for(int i=0;i<n;i++){uint32_t other=sums(pre[i],post[i+1]);Mask keep=0,d=dom[a.ids[i]];
   while(d){int v=first(d);d&=d-1;int want=(a.rhs-a.coef[i]*v)%27;if(want<0)want+=27;if(other&(1u<<want))keep|=bit(v);}
   if(!narrow(a.ids[i],keep))return false;
  }return true;
 }
''')
s=s.replace('trail.push_back({id,dom[id]});cuts+=pop(dom[id])-pop(v);dom[id]=v;', '''trail.push_back({id,dom[id]});cuts+=pop(dom[id])-pop(v);dom[id]=v;
   if(id<(int)auxadj.size())for(int task:auxadj[id])enqueue(task);''')
s=s.replace('}else {enqueue(bankTask);enqueue(familyTask);}', '}else if(id<extraStart){enqueue(bankTask);enqueue(familyTask);}')
s=s.replace('else if(task==matchTask)ok=labelmatching();else ok=families();','else if(task==matchTask)ok=labelmatching();else if(task==familyTask)ok=families();else ok=auxiliary(task-auxBase);')
s=s.replace('leaves++;if(!labelmatching(true))return false;', '''leaves++;if(!labelmatching(true))return false;
   for(int b=0;b<(int)pt.size();b++)for(int t=0;t<(int)pt[b].size();t++){
    if(pop(dom[pid[b][t]])!=1)return false;pt[b][t]=first(dom[pid[b][t]]);
   }''')
s=s.replace('if(choice<0)return witness();','''// Reader indices are selected by smallest remaining domain, with the
   // occurrence count as a tie-breaker. Plain letters are never guessed.
   for(int id:svar){int n=pop(dom[id]);int score=n*100+500;
    if(n>1&&score<best){choice=id;best=score;}}
   if(choice<0)return witness();''')
a=s.index(' void build(){');b=s.index('\n void run(){',a)
s=s[:a]+''' void build(){
   // One trajectory per card and clock, shared by all reset bodies.
   DSU ds;for(int i=0;i<110;i++)ds.add();vector<Edge> raw;
   array<int,83> last;last.fill(-1);
   for(auto &row:ct)for(int t=0;t<(int)row.size();t++)last[row[t]]=max(last[row[t]],t);
   vector<vector<int>> path(83);for(int c=0;c<83;c++)if(last[c]>=0){
    path[c].push_back(27+c);for(int t=1;t<=last[c];t++){int cur=ds.add();raw.push_back({path[c].back(),cur,t>=4?0:-1});path[c].push_back(cur);}
   }
   for(int b=0;b<(int)pt.size();b++)for(int t=0;t<(int)pt[b].size();t++){
    int ix=min(3,t);bool known=true;for(int u=max(0,t-3);u<=t;u++){if(pt[b][u]<0)known=false;else ix+=pt[b][u];}
    if(known)ds.join(path[ct[b][t]][t],ix%27);
   }
   vector<int> idx(ds.p.size(),-1);V=0;
   for(int i=0;i<(int)idx.size();i++)if(ds.root(i)==i)idx[i]=V++;
   for(int i=0;i<(int)idx.size();i++)idx[i]=idx[ds.root(i)];
   for(int j=0;j<27;j++)B[j]=idx[j];for(int c=0;c<83;c++)I[c]=idx[27+c];
   set<array<int,3>> seen;
   for(auto e:raw)if(seen.insert({idx[e.u],idx[e.v],e.a}).second)edges.push_back({idx[e.u],idx[e.v],e.a});
   adj.resize(V);for(int e=0;e<(int)edges.size();e++){auto z=edges[e];adj[z.u].push_back(e);adj[z.v].push_back(e);if(z.a>=0)byletter[z.a].push_back(e);}
   MO=V;RX=MO+27*83;RY=RX+1;bankTask=edges.size()+27;matchTask=bankTask+1;
   YO=RY+1;KO=YO+13;makegroups();for(int i=0;i<(int)groups.size();i++)groups[i].var=KO+i;
   familyTask=matchTask+1;auxBase=familyTask+1;extraStart=KO+groups.size();
   int nc=*max_element(classes.begin(),classes.end())+1;
   pvar.resize(nc);iota(pvar.begin(),pvar.end(),extraStart);totalVars=extraStart+nc;
   pid.resize(pt.size());sid.resize(pt.size());int flat=0;
   for(int b=0;b<(int)pt.size();b++)for(int t=0;t<(int)pt[b].size();t++)pid[b].push_back(pvar[classes[flat++]]);
   for(int b=0;b<(int)pt.size();b++)for(int t=0;t<(int)pt[b].size();t++){
    int ix=totalVars++;sid[b].push_back(ix);svar.push_back(ix);
    aux.push_back({0,{idx[path[ct[b][t]][t]],ix},{},0});
    vector<pair<int,int>> terms={{ix,1}};
    for(int u=max(0,t-3);u<=t;u++)terms.push_back({pid[b][u],26});
    sort(terms.begin(),terms.end());Aux eq;eq.type=1;eq.rhs=min(3,t);
    for(auto term:terms){if(!eq.ids.empty()&&eq.ids.back()==term.first)eq.coef.back()=(eq.coef.back()+term.second)%27;
     else {eq.ids.push_back(term.first);eq.coef.push_back(term.second);}}
    aux.push_back(eq);
   }
   for(auto ab:neq)aux.push_back({2,{pvar[classes[ab[0]]],pvar[classes[ab[1]]]},{},0});
   queued.resize(auxBase+aux.size());auxadj.resize(totalVars);
   for(int k=0;k<(int)aux.size();k++){for(int id:aux[k].ids)auxadj[id].push_back(auxBase+k);
    if(aux[k].type==0)for(int j=0;j<27;j++)auxadj[B[j]].push_back(auxBase+k);}
 }
''' +s[b:]
s=s.replace('dom.assign(KO+groups.size(),ALL);', 'dom.assign(totalVars,ALL);for(int id=extraStart;id<totalVars;id++)dom[id]=small;')
s=s.replace('bool ok=true;\n     for(int rank', '''bool ok=true;
     for(int b=0;b<(int)pt.size();b++)for(int t=0;t<(int)pt[b].size();t++)if(pt[b][t]>=0)ok=ok&&narrow(pid[b][t],bit(pt[b][t]));
     for(int rank''')
s=s.replace('enqueue(familyTask);enqueue(bankTask);enqueue(matchTask);for(int a=0;a<27;a++)enqueue(edges.size()+a);', 'for(int k=0;k<(int)aux.size();k++)enqueue(auxBase+k);enqueue(familyTask);enqueue(bankTask);enqueue(matchTask);enqueue(edges.size());')
# Remove censored origin share: iterate all origins until the actual call cap.
s=s.replace('cubeDeadline=min(cap,elapsed()+(cap-elapsed())/(27-cubes));','cubeDeadline=min(cap,elapsed()+slice);')
s=s.replace('for(int o:origins){', 'vector<int> active=origins;double slice=.5;while(!active.empty()&&clockok()){vector<int> nextActive;for(int o:active){')
s=s.replace('if(cubeTimedout)cubesCapped++;if(hardStop)break;', 'if(cubeTimedout){cubesCapped++;nextActive.push_back(o);}if(hardStop||solved)break;')
s=s.replace('\n   }\n }\n void output', '\n   }if(solved||hardStop)break;active=nextActive;slice*=4;cubeDeadline=cap;\n   }\n }\n void output')
s=s.replace('if(cubeTimedout)cubesCapped++;if(hardStop)break;', 'if(cubeTimedout)cubesCapped++;if(hardStop)break;')
s=s.replace('f<<"]}";\n   }f<<"}\\n";', '''f<<"]},\\"plaintext\\":[";for(int b=0;b<(int)pt.size();b++){f<<(b?",[":"[");for(int t=0;t<(int)pt[b].size();t++)f<<(t?",":"")<<pt[b][t];f<<"]";}f<<"]";
   }f<<"}\\n";''')
# Old probe mode does not accept clock equations; replace main.
s=s[:s.index('int main(')]+'''int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);Solver s;int nb;in>>s.cap>>s.seed>>nb>>s.family;
 s.pt.resize(nb);s.ct.resize(nb);s.fixedI.resize(83);s.fixedB.resize(27);s.fixedM.resize(27*83);
 for(int&v:s.fixedI)in>>v;for(int&v:s.fixedB)in>>v;for(int&v:s.fixedM)in>>v;
 int len=0;for(int b=0;b<nb;b++){int n;in>>n;len+=n;s.pt[b].resize(n);s.ct[b].resize(n);for(int&v:s.pt[b])in>>v;for(int&v:s.ct[b])in>>v;}
 s.classes.resize(len);for(int&v:s.classes)in>>v;int nq;in>>nq;for(int i=0;i<nq;i++){array<int,2>x;in>>x[0]>>x[1];s.neq.push_back(x);}
 if(!in||s.family!=0)return 3;
 // A fixed nonuniform action is rejected rather than silently canonicalized.
 for(int a=1;a<27;a++)for(int p=0;p<83;p++)if(s.fixedM[a*83+p]>=0&&s.fixedM[p]>=0&&s.fixedM[a*83+p]!=s.fixedM[p]){
  ofstream out(argv[2]);out<<"{\\"status\\":\\"UNSAT\\",\\"seconds\\":0,\\"reason\\":\\"nonuniform supplied action\\"}\\n";return 0;}
 s.stopfile=string(argv[1])+".STOP";s.run();s.output(argv[2]);cerr<<"done seconds="<<s.elapsed()<<" nodes="<<s.nodes<<"\\n";return 0;
}
'''
(R/'scripts/tone975_solver.cpp').write_text(s)
