// Finite puzzle-key audit: every complete compatible key is an explicit witness.
#include "ls1101_stress_impl.inc"
bool load(LatentSolver&s,string path){
 ifstream in(path);string mode;int nb,nc,en;in>>mode>>s.ns>>s.na>>s.pairs>>s.cap>>s.seed>>nb>>s.physicalOrigin>>s.affine>>en;
 s.enumerateAll=en;s.xcount=min(14,s.na);s.ycount=min(13,s.ns-s.na);s.full=(Mask(1)<<s.ns)-1;s.letters=(Mask(1)<<s.na)-1;
 s.pt.resize(nb);s.ct.resize(nb);s.cls.resize(nb);s.fixedI.resize(s.ns);s.fixedB.resize(s.na);s.fixedM.resize(s.na*s.ns);
 for(int&v:s.fixedI)in>>v;for(int&v:s.fixedB)in>>v;for(int&v:s.fixedM)in>>v;
 in>>nc;s.classInitial.assign(nc,s.letters);for(int c=0;c<nc;c++){int v;in>>v;if(v>=0)s.classInitial[c]=bit(v);if(v==-2)s.initialValid=false;}
 for(int b=0;b<nb;b++){int n;in>>n;s.pt[b].resize(n);s.ct[b].resize(n);s.cls[b].resize(n);for(int&v:s.pt[b])in>>v;for(int&v:s.ct[b])in>>v;for(int&v:s.cls[b])in>>v;}
 int np;in>>np;for(int i=0;i<np;i++){array<int,5>h;for(int&v:h)in>>v;s.passages.push_back(h);}in>>np;for(int i=0;i<np;i++){int c,d;in>>c>>d;s.unequal.push_back({c,d});}return bool(in);
}
bool init(LatentSolver&s){
 s.start=chrono::steady_clock::now();s.buildlatent();s.supportInit();s.supportOn=false;s.cubeDeadline=1e9;s.cap=1e9;
 s.dom.assign(s.CO+s.classInitial.size(),s.full);s.dom[s.RX]=s.dom[s.RY]=0;s.xp=s.yp=s.full;
 bool ok=s.initialValid;
 for(int c=0;c<(int)s.classInitial.size();c++)ok=ok&&s.narrow(s.CO+c,s.classInitial[c]);
 for(int j=0;j<s.na;j++)if(s.fixedB[j]>=0)ok=ok&&s.narrow(s.B[j],bit(s.fixedB[j]));
 ok=ok&&s.narrow(s.B[0],bit(s.physicalOrigin));
 for(int c=0;c<s.ns;c++)if(s.fixedI[c]>=0)ok=ok&&s.narrow(s.I[c],bit(s.fixedI[c]));
 for(int a=0;a<s.na;a++)for(int p=0;p<s.ns;p++){Mask d=s.full;if(s.fixedM[a*s.ns+p]>=0)d&=bit(s.fixedM[a*s.ns+p]);ok=ok&&s.narrow(s.mid(a,p),d);}
 s.enqueue(s.bankTask);s.enqueue(s.matchTask);for(int a=0;a<s.na;a++)s.enqueue(s.edges.size()+a);for(int e=0;e<(int)s.edges.size();e++)s.enqueue(e);for(int task=s.obsTask;task<(int)s.queued.size();task++)s.enqueue(task);return ok;
}
int variable(LatentSolver&s,int kind,int j){
 if(kind==0)return s.B[j];if(kind==1)return s.I[j];if(kind==2)return s.MO+j;
 for(int b=0;b<(int)s.cls.size();b++){if(j<(int)s.cls[b].size())return s.CO+s.cls[b][j];j-=s.cls[b].size();}abort();
}
vector<Mask>witness(LatentSolver&s,vector<int>r,vector<int>d,vector<int>m,vector<int>flat){
 vector<Mask>w(s.dom.size(),0);for(int j=0;j<s.na;j++)w[s.B[j]]|=bit(r[j]);
 Mask x=0;for(int p:r)x|=bit(p);w[s.RX]=w[s.AX]=x;w[s.RY]=w[s.AY]=s.full&~x;
 for(int q=0;q<s.ns;q++)w[s.I[d[q]]]|=bit(q);for(int j=0;j<s.na*s.ns;j++)w[s.MO+j]=bit(m[j]);
 vector<vector<int>>pt;int at=0;for(auto row:s.pt){vector<int>v;for(int t=0;t<(int)row.size();t++)v.push_back(flat[at++]);pt.push_back(v);}
 for(int b=0;b<(int)pt.size();b++)for(int t=0;t<(int)pt[b].size();t++)w[s.CO+s.cls[b][t]]|=bit(pt[b][t]);
 vector<vector<vector<int>>>pos(pt.size());
 for(int b=0;b<(int)pt.size();b++){auto deck=d;for(int t=0;t<(int)pt[b].size();t++){
   vector<int>inv(s.ns);for(int q=0;q<s.ns;q++)inv[deck[q]]=q;pos[b].push_back(inv);
   rotate(deck.begin(),deck.begin()+1,deck.end());if(t>=3){auto old=deck;for(int q=0;q<s.ns;q++)deck[q]=old[m[pt[b][t-3]*s.ns+q]];}
 }}
 for(auto rec:s.auditPaths){int node=rec[0],b=rec[1],c=rec[2],t=rec[3];w[node]|=bit(pos[b][t][c]);}
 // Every ordinary variable has precisely one value for a complete legal key.
 for(int i=0;i<(int)w.size();i++)if(i!=s.RX&&i!=s.RY&&i!=s.AX&&i!=s.AY)if(pop(w[i])!=1){cerr<<"witness mapping conflict "<<i<<"\n";exit(11);}
 return w;
}
bool contains(LatentSolver&s,vector<Mask>&w){
 if((s.dom[s.RX]&~w[s.RX])||(s.dom[s.RY]&~w[s.RY])||(w[s.AX]&~s.dom[s.AX])||(w[s.AY]&~s.dom[s.AY])||(w[s.RX]&~s.xp)||(w[s.RY]&~s.yp))return false;
 for(int i=0;i<(int)w.size();i++)if(i!=s.RX&&i!=s.RY&&i!=s.AX&&i!=s.AY)if(!(s.dom[i]&w[i]))return false;return true;
}
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream f(argv[1]);ofstream out(argv[2]);int cases;f>>cases;out<<"[";
 for(int ci=0;ci<cases;ci++){
   string path;int nr;f>>path>>nr;LatentSolver s;if(!load(s,path))return 3;bool ok=init(s);
   for(int j=0;j<nr;j++){int kind,idx;unsigned mask;f>>kind>>idx>>mask;if(ok)ok=s.narrow(variable(s,kind,idx),Mask(mask));}
   int nk;f>>nk;vector<vector<Mask>>ws;
   for(int k=0;k<nk;k++){vector<int>r(2),d(5),m(10),flat;int nt=0;for(auto row:s.pt)nt+=row.size();flat.resize(nt);for(int&v:r)f>>v;for(int&v:d)f>>v;for(int&v:m)f>>v;for(int&v:flat)f>>v;ws.push_back(witness(s,r,d,m,flat));}
   if(ok)ok=s.propagate();bool base=ok;
   if(nk&&(!base)){cerr<<"BASE_FALSE_NEGATIVE "<<ci<<"\n";return 12;}
   for(auto&w:ws)if(!contains(s,w)){cerr<<"BASE_KEY_LOST "<<ci<<"\n";return 13;}
   bool doomed=false;if(base){for(int i=0;i<(int)s.dom.size();i++)if(i!=s.RX&&i!=s.RY&&i!=s.AX&&i!=s.AY){Mask legal=0;for(auto&w:ws)legal|=w[i];if(s.dom[i]&~legal)doomed=true;}}
   if(base){s.supportOn=true;ok=s.propagate();}
   if(nk&&!ok){cerr<<"CUT_FALSE_NEGATIVE "<<ci<<"\n";return 14;}
   for(auto&w:ws)if(!contains(s,w)){cerr<<"CUT_KEY_LOST "<<ci<<"\n";return 15;}
   bool pruned=s.supportRemoved||s.supportRefutations;
   out<<(ci?",":"")<<"{\"state\":"<<ci<<",\"compatible_keys\":"<<nk<<",\"baseline_admitted\":"<<(base?"true":"false")<<",\"doomed_choice\":"<<(doomed?"true":"false")<<",\"cut_pruned\":"<<(pruned?"true":"false")<<",\"after_admitted\":"<<(ok?"true":"false");s.supportOutput(out);out<<"}";
 }out<<"]\n";return f?0:4;
}
