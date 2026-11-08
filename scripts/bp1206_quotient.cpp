// Exhaustive support-partition invariant screen, followed by exact comparison.
#define CD1186_LIBRARY
#include "bp1206_solver.cpp"
#include <cstdint>
struct Site{Bits mask;array<int,3> rep;int size;};
struct Rec{uint64_t hash;uint32_t si;uint16_t P,k;bool operator<(const Rec&o)const{return tie(hash,P,k,si)<tie(o.hash,o.P,o.k,o.si);}};
uint64_t mix(uint64_t x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
vector<uint64_t> partition(const vector<Bits>&m){vector<uint64_t> p(83);for(int x=0;x<83;x++)for(int j=0;j<(int)m.size();j++)if((m[j]>>x)&1)p[x]|=1ULL<<j;sort(p.begin(),p.end());return p;}
int main(int argc,char**argv){
 if(argc!=3)return 2;int name=stoi(argv[1]);ofstream out(argv[2]);Fast en;en.name=name;en.init();en.buildLut();vector<int> periods={13,17,19,23};map<Bits,int> ids;vector<Site>s;long raw=0;
 for(int u=1;u<83;u++)for(int e=1;e<82;e++)if(gcd(e,82)==1)for(int c=0;c<83;c++){
  Bits m=0;for(int a=0;a<27;a++)m|=Bits(1)<<((u*en.powers[e][a]+c)%83);raw++;
  auto it=ids.find(m);if(it==ids.end()){ids[m]=s.size();s.push_back({m,{u,e,c},1});}else s[it->second].size++;
 }
 vector<Rec> records;records.reserve(s.size()*64);auto start=chrono::steady_clock::now();
 for(int P:periods)for(int k=0;k<16;k++){
  en.key.P=P;en.key.k=k;
  for(int i=0;i<(int)s.size();i++){
   en.fs.fill(false);for(int z=0;z<12;z++)en.chunks[z]=(unsigned)(s[i].mask>>(z*7))&127;
   array<Bits,49>m;for(int t=0;t<49;t++)m[t]=en.mask(t%P);
   uint64_t h=0x123456789abcdefULL;
   for(int a=0;a<13;a++)for(int b=a+1;b<13;b++)h=mix(h^(pop(m[a]&m[b])+1));
   for(int t:{13,17,19,23,24,48})for(int a:{0,1,2,4,8})h=mix(h^(pop(m[a]&m[t])+1));
   records.push_back({h,(uint32_t)i,(uint16_t)P,(uint16_t)k});
  }
  cerr<<"BANK "<<name<<' '<<P<<' '<<k<<' '<<records.size()<<endl;
 }
 sort(records.begin(),records.end());long candidates=0,distinct=0,unresolved=0;vector<array<int,6>> examples;
 auto support=[&](const Rec&r){en.key.P=r.P;en.key.k=r.k;en.fs.fill(false);for(int z=0;z<12;z++)en.chunks[z]=(unsigned)(s[r.si].mask>>(z*7))&127;vector<Bits>m;for(int t=0;t<49;t++)m.push_back(en.mask(t%r.P));return partition(m);};
 for(size_t a=0;a<records.size();){size_t b=a+1;while(b<records.size()&&records[b].hash==records[a].hash)b++;
  for(size_t i=a;i<b;i++)for(size_t j=i+1;j<b;j++){candidates++;auto x=support(records[i]),y=support(records[j]);if(x!=y)distinct++;else{unresolved++;if(examples.size()<20)examples.push_back({records[i].P,records[i].k,(int)records[i].si,records[j].P,records[j].k,(int)records[j].si});}}
  a=b;
 }
 map<int,int>hist;for(auto&r:s)hist[r.size]++;
 out<<"{\"status\":\""<<(unresolved?"UNRESOLVED":"PASS")<<"\",\"base_id\":"<<name<<",\"raw_site_tuples\":"<<raw<<",\"site_representatives\":"<<s.size()<<",\"outer_representatives\":"<<records.size()<<",\"raw_outer_tuples\":"<<raw*64<<",\"support_hash_candidate_pairs\":"<<candidates<<",\"exactly_distinguished_pairs\":"<<distinct<<",\"unresolved_pairs\":"<<unresolved<<",\"class_sizes\":{";bool first=true;for(auto [z,n]:hist){if(!first)out<<',';first=false;out<<'"'<<z<<"\":"<<n*64;}out<<"},\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<",\"examples\":[";first=true;for(auto r:examples){if(!first)out<<',';first=false;arrayjson(out,r);}out<<"]}\n";
 // Exact class expansion; each member's a->representative a permutation follows
 // by matching its site value. The shared glyph permutation is identity.
 ofstream bulk(string(argv[2])+".classes");for(auto&r:s){bulk<<r.rep[0]<<' '<<r.rep[1]<<' '<<r.rep[2]<<' '<<r.size<<'\n';}
 return 0;
}
