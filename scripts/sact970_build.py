"""Produce the owned rank-family fork of the preserved 965 diagnostic snapshot."""
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'scripts/kprt965_diagnostic_v2.cpp').read_text()
s=s.replace('// Independent known-plaintext I_ARC solver. No historical solver code/imports.',
            '// Step970 structured-action fork of the preserved step965 diagnostic snapshot.')

def replace(old,new):
    global s
    assert s.count(old)==1,(old[:100],s.count(old))
    s=s.replace(old,new)

replace('struct Solver{', '''struct FamilyGroup{
 int side,cls,var;
 vector<int> letters;
 vector<array<array<int,14>,27>> table;
};
struct Solver{''')
replace(' double cap;uint32_t seed;', ''' int family=0,YO,KO,familyTask;
 vector<FamilyGroup> groups;
 uint64_t familyCalls=0;
 double cap;uint32_t seed;''')
replace(' int mid(int a,int p){return MO+a*83+p;}', ''' int canonical(int a){return family==0?0:family==1?a%3:a;}
 int mid(int a,int p){return MO+canonical(a)*83+p;}
 void makegroups(){
  int classes=family==1?3:1;
  for(int side=0;side<2;side++)for(int cls=0;cls<classes;cls++){
   FamilyGroup g;g.side=side;g.cls=cls;int m=side?13:14;
   for(int a=cls;a<27;a+=classes)g.letters.push_back(a);
   for(int v=0;v<(family>=3?4:1);v++)for(int u=0;u<m;u++){
    array<array<int,14>,27> tab;
    for(int a=0;a<27;a++){
     iota(tab[a].begin(),tab[a].end(),0);
     int st=u;
     if(family==2)st+=a;
     array<int,6> ep={0,1,2,3,4,5};
     if(family==3&&(__builtin_popcount(unsigned(a&v))%2))ep={0,2,1,4,3,5};
     if(family==4){int r=(a+v*(a/3))%5;array<int,6> roster;roster[0]=0;for(int j=0;j<5;j++)roster[j+1]=1+(j+r)%5;
      for(int k=0;k<3;k++){ep[2*k]=roster[k];ep[2*k+1]=roster[5-k];}}
     for(int k=0;k<3;k++){int x=(st+ep[2*k])%m,y=(st+ep[2*k+1])%m;swap(tab[a][x],tab[a][y]);}
    }g.table.push_back(tab);
   }groups.push_back(g);
  }
 }
 int rankid(int side,int i){return side?YO+i:B[(i-origin+27)%27];}
 bool families(){
  familyCalls++;
  array<array<Mask,83>,27> allowed;
  for(int a=0;a<27;a++)for(int p=0;p<83;p++)allowed[a][p]=bit(p);
  for(auto &g:groups){
   int m=g.side?13:14;
   array<Mask,14>d{},supported{};
   for(int i=0;i<m;i++)d[i]=dom[rankid(g.side,i)];
   Mask alive=dom[g.var],keep=0;
   while(alive){
    int c=first(alive);alive&=alive-1;auto support=d;bool ok=true;
    for(int a:g.letters){
     // Tied letters share one physical action variable; checking its other
     // copies adds no pruning or evidence.
     if(canonical(a)!=a)continue;
     for(int i=0;i<m;i++){
      int j=g.table[c][a][i];Mask possible=0,ps=d[i];
      while(ps){int p=first(ps);ps&=ps-1;
       if(j==i){if(dom[mid(a,p)]&bit(p))possible|=bit(p);}
       else if(dom[mid(a,p)]&d[j]&~bit(p))possible|=bit(p);
      }
      support[i]&=possible;
      if(!support[i]){ok=false;break;}
     }if(!ok)break;
    }
    if(ok){keep|=bit(c);for(int i=0;i<m;i++)supported[i]|=support[i];}
   }
   if(!narrow(g.var,keep))return false;
   for(int i=0;i<m;i++)if(!narrow(rankid(g.side,i),supported[i]))return false;
   for(int a:g.letters){
    if(canonical(a)!=a)continue;
    for(int i=0;i<m;i++){
     Mask dest=0,cs=keep;bool allmove=true;
     while(cs){int c=first(cs);cs&=cs-1;int j=g.table[c][a][i];
      if(j==i)allmove=false;else dest|=d[j];
     }
     Mask ps=d[i];while(ps){int p=first(ps);ps&=ps-1;allowed[a][p]|=dest;}
     if(allmove&&pop(d[i])==1)allowed[a][first(d[i])]&=~d[i];
    }
   }
  }
  for(int a=0;a<27;a++)if(canonical(a)==a)
   for(int p=0;p<83;p++)if(!narrow(mid(a,p),allowed[a][p]))return false;
  return true;
 }''')
replace('   }else if(id<MO+27*83){', '   }else if(id<MO+27*83){enqueue(familyTask);')
replace('   }else enqueue(bankTask);', '   }else {enqueue(bankTask);enqueue(familyTask);}')
replace('   // Role masks are recomputed before any subsequent action propagation.','   enqueue(familyTask);\n   // Role masks are recomputed before any subsequent action propagation.')
replace('   for(int k=0;k<27;k++)bd[k]=dom[B[(k-origin+27)%27]];', '   for(int k=0;k<27;k++)bd[k]=dom[B[(k-origin+27)%27]];\n   array<Mask,13> ys{};')
replace('return !(rx&bit(p))&&(!(ry&bit(p))||p-k<13);', 'return p>=k&&!(rx&bit(p))&&(!(ry&bit(p))||p-k<13)&&(p-k>=13||(dom[YO+p-k]&bit(p)));')
replace('if((p||!fst)&&skip(p,k)&&g[p+1][k][0]&&p-k<13)yy|=bit(p);','if((p||!fst)&&skip(p,k)&&g[p+1][k][0]&&p-k<13){yy|=bit(p);ys[p-k]|=bit(p);}')
replace('   bool changed=xx!=xp||yy!=yp;xp=xx;yp=yy;', '   for(int i=0;i<13;i++)if(!narrow(YO+i,ys[i]))return false;\n   enqueue(familyTask);\n   bool changed=xx!=xp||yy!=yp;xp=xx;yp=yy;')
replace('else ok=labelmatching();','else if(task==matchTask)ok=labelmatching();else ok=families();')
replace('   for(int a=0;a<27;a++){\n     iota(answerM[a].begin(),answerM[a].end(),0);\n     if(!completeaction(a,xp,3,answerM[a])||!completeaction(a,yp,3,answerM[a]))return false;\n   }', '''   for(int a=0;a<27;a++)iota(answerM[a].begin(),answerM[a].end(),0);
   for(auto &g:groups){
    int m=g.side?13:14;bool found=false;Mask cs=dom[g.var];
    while(cs&&!found){int c=first(cs);cs&=cs-1;bool ok=true;
     for(int a:g.letters)for(int i=0;i<m;i++){
      int p=first(dom[rankid(g.side,i)]),r=first(dom[rankid(g.side,g.table[c][a][i])]);
      if(!(dom[mid(a,p)]&bit(r)))ok=false;
     }
     if(ok){found=true;for(int a:g.letters)for(int i=0;i<m;i++){
      int p=first(dom[rankid(g.side,i)]),r=first(dom[rankid(g.side,g.table[c][a][i])]);answerM[a][p]=r;
     }}
    }if(!found)return false;
   }''')
replace('   // Unobserved labels need no arbitrary guesses: matching completion below.', '''   for(auto &g:groups){int n=pop(dom[g.var]);int score=n*100+10;
    if(n>1&&score<best){best=score;choice=g.var;}}
   // Unobserved labels need no arbitrary guesses: matching completion below.''')
replace('if(n>1&&score<best){best=score;choice=B[j];}}', 'if(n>1&&score<best){best=score;choice=B[j];}}')
replace('if(seen.insert({idx[e.u],idx[e.v],e.a}).second)edges.push_back({idx[e.u],idx[e.v],e.a});','if(seen.insert({idx[e.u],idx[e.v],e.a<0?-1:canonical(e.a)}).second)edges.push_back({idx[e.u],idx[e.v],e.a<0?-1:canonical(e.a)});')
replace('   queued.resize(matchTask+1);', '''   YO=RY+1;KO=YO+13;makegroups();for(int i=0;i<(int)groups.size();i++)groups[i].var=KO+i;
   familyTask=matchTask+1;queued.resize(familyTask+1);''')
replace('     dom.assign(RY+1,ALL);', '     dom.assign(KO+groups.size(),ALL);for(auto &g:groups)dom[g.var]=(Mask(1)<<g.table.size())-1;')
replace('     enqueue(bankTask);enqueue(matchTask);for(int a=0;a<27;a++)', '     enqueue(familyTask);enqueue(bankTask);enqueue(matchTask);for(int a=0;a<27;a++)')
replace('s.cap>>s.seed>>nb;', 's.cap>>s.seed>>nb>>s.family;')
replace(' if(!in)return 3;s.stopfile=', ' if(!in||s.family<0||s.family>4)return 3;s.stopfile=')
replace(' if(argc!=3)return 2;ifstream in(argv[1]);Solver s;int nb;', ''' if(argc==4&&string(argv[1])=="--probe"){
  ifstream in(argv[2]);Solver s;in>>s.family;s.build();
  s.dom.assign(s.KO+s.groups.size(),ALL);s.dom[s.RX]=s.dom[s.RY]=0;
  vector<int> bank(27);for(int &p:bank)in>>p;
  for(int i=0;i<27;i++)s.dom[s.B[i]]=bit(bank[i]);
  vector<int> y;for(int p=0;(int)y.size()<13;p++)if(!binary_search(bank.begin(),bank.end(),p))y.push_back(p);
  for(int i=0;i<13;i++)s.dom[s.YO+i]=bit(y[i]);
  for(auto &g:s.groups){uint64_t v;in>>v;s.dom[g.var]=v;}
  int count;in>>count;
  for(int k=0;k<count;k++){int a,p,q;in>>a>>p>>q;s.dom[s.mid(a,p)]&=bit(q);}
  if(!in)return 3;bool ok=s.families();ofstream out(argv[3]);out<<"{\\"ok\\":"<<(ok?"true":"false")<<",\\"alive\\":[";
  for(int i=0;i<(int)s.groups.size();i++){if(i)out<<",";out<<"[";Mask cs=s.dom[s.groups[i].var];bool comma=false;
   while(cs){int c=first(cs);cs&=cs-1;if(comma)out<<",";out<<c;comma=true;}out<<"]";}
  out<<"]}\\n";return 0;
 }
 if(argc!=3)return 2;ifstream in(argv[1]);Solver s;int nb;''')
replace('<<",\\\"nodes\\\":"<<nodes,','<<",\\\"nodes\\\":"<<nodes,') if False else None
# Suppress chatter: progress remains in the ignored per-call log.
replace('double nextProgress=30,', 'double nextProgress=300,')
replace('nextProgress+=30;', 'nextProgress+=300;')
(ROOT/'scripts/sact970_solver.cpp').write_text(s)
print('Owned family solver source built')
