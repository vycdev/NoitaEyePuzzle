// Read-only harness for the production effective-action marginalizer.
#define main solver289_entry
#include "search289.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);ofstream out(argv[2]);in>>n>>a>>f>>m;
 S.resize(n);read.resize(a);F.resize(f);for(int& x:S)in>>x;for(int& x:read)in>>x;for(int& x:F)in>>x;
 inside.assign(n,false);for(int x:F)inside[x]=true;
 auto options=make_domain();out<<setprecision(23);
 for(const auto& op:options){Vec t;for(int j=0;j<n;j++)t.push_back(op.t[j]);out<<join(t)<<'\t'<<op.mass<<'\t'<<join(op.pairs)<<'\t';
  for(int letter=0;letter<a;letter++){bool ok=true;for(int r:read)if(S[op.t[r]]==read[letter])ok=false;out<<(ok?'1':'0');}out<<'\n';}
}
