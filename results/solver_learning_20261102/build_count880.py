from pathlib import Path
D=Path(__file__).resolve().parent
s=(D/'PI.cpp').read_text()
s=s.replace('uint64_t nodes=0,','set<vector<vector<int>>> countedtexts; uint64_t classcount=0;\n uint64_t nodes=0,')
a=s.index(' bool complete(){');b=s.index(' bool dfs(',a)
s=s[:a]+''' uint64_t sidecount(int a,int side){
  auto &pool=pools[side];int free=0,need=3-paircount(a,side);for(int j=0;j<(int)pool.size();j++)if(T[a*N+pool[j]]<0)free|=1<<j;
  vector<int64_t> memo((1<<pool.size())*4,-1);
  auto dp=[&](auto &&self,int mask,int k)->uint64_t{
   if(k<0||__builtin_popcount((unsigned)mask)<2*k)return 0;if(!mask)return k==0;
   int idx=mask*4+k;if(memo[idx]>=0)return memo[idx];int j=__builtin_ctz((unsigned)mask),p=pool[j],rest=mask^(1<<j);uint64_t z=0;
   if(dom[a*N+p]&bit(p))z+=self(self,rest,k);
   if(k)for(int h=j+1;h<(int)pool.size();h++)if((rest&(1<<h))&&(dom[a*N+p]&bit(pool[h]))&&(dom[a*N+pool[h]]&bit(p)))z+=self(self,rest^(1<<h),k-1);
   memo[idx]=z;return z;
  };return dp(dp,free,need);
 }
 bool complete(){
  uint64_t z=1;for(int a=0;a<A;a++)for(int side=0;side<2;side++)z*=sidecount(a,side);
  if(z){if(firstwitness<0){firstwitness=elapsed();bestplain=plain;}classcount+=z;solutions+=z;countedtexts.insert(plain);}return false;
 }
'''+s[b:]
s=s.replace('set<vector<vector<int>>> uniqueplain(allplain.begin(),allplain.end());','auto uniqueplain=countedtexts;')
s=s.replace('<<",\\"solutions\\":"<<solutions','<<",\\"class_count\\":"<<classcount<<",\\"solutions\\":"<<solutions')
(D/'counter880.cpp').write_text(s)
