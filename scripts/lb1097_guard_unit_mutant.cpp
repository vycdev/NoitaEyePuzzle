// Isolated watch audit using the REAL buildlatent descriptors and watchers.
// All other propagation/physical transitions are explicitly projected out.
#include "lb1097_guard_mutant_impl.inc"
LatentSolver load(const string& file){
 ifstream in(file);string mode;in>>mode;LatentSolver s;int nb,nc,en;
 in>>s.ns>>s.na>>s.pairs>>s.cap>>s.seed>>nb>>s.physicalOrigin>>s.affine>>en;
 s.xcount=min(14,s.na);s.ycount=min(13,s.ns-s.na);s.full=(Mask(1)<<s.ns)-1;s.letters=(Mask(1)<<s.na)-1;
 s.pt.resize(nb);s.ct.resize(nb);s.cls.resize(nb);s.fixedI.resize(s.ns);s.fixedB.resize(s.na);s.fixedM.resize(s.ns*s.na);
 for(auto&v:s.fixedI)in>>v;for(auto&v:s.fixedB)in>>v;for(auto&v:s.fixedM)in>>v;
 in>>nc;s.classInitial.assign(nc,s.letters);for(int c=0;c<nc;c++){int v;in>>v;if(v>=0)s.classInitial[c]=bit(v);}
 for(int b=0;b<nb;b++){int n;in>>n;s.pt[b].resize(n);s.ct[b].resize(n);s.cls[b].resize(n);for(auto&v:s.pt[b])in>>v;for(auto&v:s.ct[b])in>>v;for(auto&v:s.cls[b])in>>v;}
 int n;in>>n;while(n--){array<int,5> h;for(auto&v:h)in>>v;s.passages.push_back(h);}in>>n;while(n--){int c,d;in>>c>>d;s.unequal.push_back({c,d});}
 if(!in)throw runtime_error("bad audit native input");s.buildlatent();return s;
}
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);ofstream out(argv[2]);int packets;in>>packets;out<<"[";
 for(int packet=0;packet<packets;packet++){
  string file;int count;in>>file>>count;auto base=load(file);int gi=-1,u=-1,v=-1;
  for(int g=0;g<(int)base.guards.size()&&gi<0;g++)if(!base.guards[g].eq.empty())for(auto [x,y]:base.guards[g].positions)if(x!=y){gi=g;u=x;v=y;break;}
  if(gi<0)throw runtime_error("no nontrivial production watched guard");int task=base.guardTask+gi;
  // Retain the production-generated watch registrations for this guard only.
  for(auto& row:base.adj)row.clear();for(auto& row:base.nodeWatch)row.erase(remove_if(row.begin(),row.end(),[&](int t){return t!=task;}),row.end());
  for(auto& row:base.classWatch)row.erase(remove_if(row.begin(),row.end(),[&](int t){return t!=task;}),row.end());base.B.fill(-1);base.I.fill(-1);
  int sat=0;uint64_t calls=0,active=0;
  for(int k=0;k<count;k++){
   int left,right;in>>left>>right;auto s=base;s.cap=60;s.start=chrono::steady_clock::now();s.stopfile="";
   s.dom.assign(s.CO+s.classInitial.size(),s.full);for(int c=0;c<(int)s.classInitial.size();c++)s.dom[s.CO+c]=s.letters;
   s.q.clear();s.head=0;fill(s.queued.begin(),s.queued.end(),0);s.dom[u]=bit(left);s.dom[v]=bit(right);
   s.enqueue(task);bool ok=s.propagate();
   // Contexts were latent on first visit. These production class watches must
   // reschedule the actual guard after the contexts become equal.
   if(ok)for(auto [c,d]:s.guards[gi].eq){if(!s.narrow(s.CO+c,bit(0))||!s.narrow(s.CO+d,bit(0))){ok=false;break;}}
   if(ok)ok=s.propagate();sat+=ok;calls+=s.guardCalls;active+=s.guardActive;
  }
  if(packet)out<<",";out<<"{\"packet\":"<<packet<<",\"states\":"<<count<<",\"sat\":"<<sat<<",\"guard_calls\":"<<calls<<",\"guard_activations\":"<<active<<",\"guard_index\":"<<gi<<",\"watched_equalities\":"<<base.guards[gi].eq.size()<<",\"transport_pairs\":"<<base.guards[gi].positions.size()<<",\"nodes\":["<<u<<","<<v<<"]}";
 }out<<"]\n";return 0;
}
