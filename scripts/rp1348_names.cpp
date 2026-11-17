// Row-pool practice-puzzle naming. The inherited scorer/rounding stay unchanged.
#define main inherited_1298_main
#include "tt1298_search.cpp"
#undef main

int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 if(argc!=5)return 1;
 ifstream f(argv[1]);f>>n>>a>>m;rs.resize(a);lookup.assign(n,-1);
 for(int j=0;j<a;++j){f>>rs[j];lookup[rs[j]]=j;}
 ct.resize(m);crib.resize(m);
 for(int b=0;b<m;++b){int z;f>>z;ct[b].resize(z);crib[b].resize(z);for(int&v:ct[b])f>>v;for(int&v:crib[b])f>>v;}
 lp.resize(27+27*27+27*27*27+27*27*27*27);
 ifstream lm(argv[2],ios::binary);lm.read((char*)lp.data(),lp.size()*sizeof(double));if(!lm)return 2;
 Key k;k.q.resize(n);iota(k.q.begin(),k.q.end(),0);k.t.assign(a,vector<int>(n));
 ifstream rows(argv[3]);for(auto&r:k.t)for(int&v:r)rows>>v;if(!rows)return 3;
 // Every available prefix equation is exact when jointly consistent. Otherwise
 // round its counts by the inherited exact maximum-weight bijection.
 vector<vector<double>> w(n,vector<double>(n));
 vector<int> pinned(n,-1),inv(n,-1);bool consistent=true;int forced=0;
 for(int b=0;b<m;++b){
  vector<int>d(n),nd(n);iota(d.begin(),d.end(),0);
  for(int t=0;t<int(ct[b].size())&&crib[b][t]>=0;++t){
   int x=crib[b][t],origin=d[rs[x]],y=ct[b][t];w[origin][y]+=4;
   if((pinned[origin]>=0&&pinned[origin]!=y)||(inv[y]>=0&&inv[y]!=origin))consistent=false;
   pinned[origin]=y;inv[y]=origin;
   for(int r=0;r<n;++r)nd[r]=d[(k.t[x][r]+1)%n];d.swap(nd);
  }
 }
 for(int v:pinned)forced+=v>=0;
 k.q=assignment(w);Key best=k;Eval be=evaluate(k,true);
 // A consistent complete prefix system fixes the names exactly. For other
 // rows, four inherited fitnames/evaluate proposals use only projected text.
 if(!(consistent&&forced==n)){
  for(int it=0;it<4;++it){
   Key next=fitnames(k,evaluate(k,true).text);Eval e=evaluate(next,true);
   if(e.score>be.score){best=next;be=e;}k=next;
  }
 }
 save(argv[4],best,be,0,0,0,0,0);
 cerr<<"PREFIX_NAMES consistent "<<consistent<<" forced "<<forced<<endl;
 return 0;
}
