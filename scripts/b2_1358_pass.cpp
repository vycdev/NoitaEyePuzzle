// Input-only scaling measurement: one complete unchanged coordinate pass.
#define RP1348_LIBRARY
#include "rp1348_names.cpp"
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 if(argc!=6)return 1;load_rowpool_packet(argv[1],argv[2]);
 ifstream pool(argv[3]);int count;pool>>count;vector<vector<int>>moves(a,vector<int>(n));for(auto&r:moves)for(int&v:r)pool>>v;if(!pool)return 2;
 ifstream bank(argv[4]);int nn,aa;bank>>nn>>aa;if(nn!=n||aa!=a)return 3;
 vector<vector<vector<int>>>options(a);for(auto&b:options){int z;bank>>z;b.assign(z,vector<int>(n));for(auto&r:b)for(int&v:r)bank>>v;}if(!bank)return 4;
 vector<int>freq(a),order(a-1);iota(order.begin(),order.end(),1);for(auto&r:crib)for(int x:r)if(x>=0)++freq[x];stable_sort(order.begin(),order.end(),[&](int x,int y){return freq[x]>freq[y];});
 auto start=Clock::now();auto initial=rowpool_names(moves);auto cur=initial.first;auto ce=initial.second;long long calls=1;
 ofstream out(argv[5]);out.precision(17);out<<"{\"letters\":[";bool first=true;
 for(int j:order){auto began=Clock::now();auto best=cur;auto be=ce;long long before=calls;
  for(auto&row:options[j]){if(row==cur.t[j])continue;auto proposed=cur.t;proposed[j]=row;auto v=rowpool_names(proposed);++calls;if(v.second.score>be.score){best=std::move(v.first);be=std::move(v.second);}}
  if(be.score>ce.score){cur=std::move(best);ce=std::move(be);}
  if(!first)out<<',';first=false;out<<"{\"letter\":"<<j<<",\"calls\":"<<calls-before<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-began).count()<<'}';
 }
 out<<"],\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<",\"calls\":"<<calls<<",\"objective\":"<<ce.score<<"}\n";return 0;
}
