"""Copy PREFIX83; add exact sparse incidence queries and frozen LMBEST ordering."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'scripts/p83_1371_refill.cpp').read_text()
s=s.replace('// FULLBLANK1367: lazy text representatives for synthetic practice puzzles.','// INDEX83/1375: exact indexed refill for synthetic practice card puzzles.')
s=s.replace('#include <set>','#include <set>\n#include <memory>\n#include <tuple>')
s=s.replace(' bool legalfilter(int p){',' bool unindexed_legalfilter(int p){',1)
s=s.replace('#include <set>','#include <set>\n#include <map>')
s=s.replace(' bool unindexed_legalfilter(int p){',' bool scanned_legalfilter(int p){',1)

a=s.index(' void leaf(')
index=r'''
 // Shared immutable row incidence lists: (touched input, image before advance).
 // Letter-specific legality remains candidate(p,row,forced), exactly as1371.
 // Audit-only exact memoization of the unchanged reference scan. No search
 // arm uses this cache. Failed partially mutating calls are never memoized.
 struct RefResult{bool ok;vector<Mask> out;};
 vector<map<vector<Mask>,RefResult>> refcache;
 uint64_t reference_cache_hits=0,reference_cache_misses=0;
 bool unindexed_legalfilter(int p){
  if(!audit||indexed)return scanned_legalfilter(p);
  bool single=true;vector<Mask> before(n);
  for(int r=0;r<n;++r){before[r]=d[ix(p,r)];single&=pc(before[r])==1;}
  if(single)return scanned_legalfilter(p);
  if(refcache.empty())refcache.resize(a);
  auto it=refcache[p].find(before);
  if(it!=refcache[p].end()){
   ++reference_cache_hits;const auto&v=it->second;if(!v.ok)return false;
   for(int r=0;r<n;++r)if(!reduce(ix(p,r),v.out[r]))return false;return true;
  }
  ++reference_cache_misses;size_t mark=trail.size();bool ok=scanned_legalfilter(p);
  if(ok||mark==trail.size()){vector<Mask> after(n);for(int r=0;r<n;++r)after[r]=d[ix(p,r)];refcache[p].emplace(std::move(before),RefResult{ok,std::move(after)});}
  return ok;
 }
 vector<vector<uint32_t>> incidence;
 size_t index_bytes=0;bool indexed=true,bestfirst=false;
 uint64_t indexed_queries=0,indexed_candidates=0;
 void makeindex(){
  incidence.resize(n*n);vector<size_t> counts(n*n,0);
  for(const auto&row:catalogue)for(int j=0;j<row.len;++j)++counts[row.site[j]*n+row.image[j]];
  for(int i=0;i<n*n;++i)incidence[i].reserve(counts[i]);
  for(uint32_t k=0;k<catalogue.size();++k){const auto&row=catalogue[k];for(int j=0;j<row.len;++j)incidence[row.site[j]*n+row.image[j]].push_back(k);}
  index_bytes=incidence.capacity()*sizeof(incidence[0]);for(const auto&v:incidence)index_bytes+=v.capacity()*sizeof(uint32_t);
 }
 bool legalfilter(int p){
  if(!indexed)return unindexed_legalfilter(p);
  Mask forced=0;bool single=true;
  for(int r=0;r<n;++r){if(!(d[ix(p,r)]&(Mask(1)<<((r+1)%n))))forced|=Mask(1)<<r;single&=pc(d[ix(p,r)])==1;}
  // Keep1371's direct singleton test, including row0.
  if(single||p==0)return unindexed_legalfilter(p);
  vector<Mask> unions(n,0);uint64_t count=0;Mask always=full;
  if(forced){
   // A row must touch every forced site. Enumerate the smallest incidence union.
   int anchor=-1;size_t smallest=SIZE_MAX;Mask f=forced;
   while(f){int r=bit(f);f&=f-1;size_t z=0;Mask m=d[ix(p,r)];
    while(m){int y=bit(m);m&=m-1;z+=incidence[r*n+(y+n-1)%n].size();}
    if(z<smallest){smallest=z;anchor=r;}
   }
   if(anchor<0)return false;Mask m=d[ix(p,anchor)];
   while(m){int y=bit(m);m&=m-1;++indexed_queries;
    for(uint32_t k:incidence[anchor*n+(y+n-1)%n]){const auto&row=catalogue[k];++indexed_candidates;if(!candidate(p,row,forced))continue;
     ++count;always&=row.support;for(int j=0;j<row.len;++j)unions[row.site[j]]|=Mask(1)<<((row.image[j]+1)%n);
    }
   }
  }else{
   // Identity supports all baseline edges. Each other edge is supported iff an
   // incident legal row survives the current facts. Unsupported rows never scan.
   bool id=candidate(p,catalogue[0],0);if(!id)return unindexed_legalfilter(p);
   count=1;always=0;
   for(int r=0;r<n;++r){Mask m=d[ix(p,r)]&~(Mask(1)<<((r+1)%n));
    while(m){int y=bit(m);m&=m-1;++indexed_queries;
     for(uint32_t k:incidence[r*n+(y+n-1)%n]){++indexed_candidates;if(candidate(p,catalogue[k],0)){unions[r]|=Mask(1)<<y;break;}}
    }
   }
  }
  if(!count)return false;
  for(int r=0;r<n;++r){if(!(always&(Mask(1)<<r)))unions[r]|=Mask(1)<<((r+1)%n);if(!reduce(ix(p,r),unions[r]))return false;}
  return true;
 }
'''
s=s[:a]+index+s[a:]
lb=(R/'scripts/lb1370_refill.cpp').read_text()
b=lb.index(' // Global beam ranking');e=lb.index('\n void run(){',b)
beam=lb[b:e].replace('Partial partial(){','Partial scorepartial(){').replace('Partial p=partial();','Partial p=scorepartial();')
beam=beam.replace('size_t beam_width=20000,frontier_cap=0,frontier_peak=0;','size_t beam_width=20000,frontier_cap=0,frontier_peak=0,frontier_bytes=256ull<<20;')
beam=beam.replace('size_t(256ull<<20)','frontier_bytes')
beam=beam.replace('clearq();trail.clear();++nodes;','clearq();trail.clear();partial();++nodes;')
beam=beam.replace('seen_text.count(packed(p.text))','seen_text.count(p.text)')
s=s.replace(' void run(){',beam+'\n void run(){')
s=s.replace('   trail.clear();uint64_t allowance=512;','   trail.clear();if(bestfirst){best_first();output();return;}uint64_t allowance=512;')
s=s.replace('makecatalogue();','makecatalogue();if(indexed)makeindex();')
# optional input extension, absent for unchanged1371 input.
s=s.replace('if(!in)throw runtime_error("bad input");if(!ok)', '''if(!in)throw runtime_error("bad input");
  if(bestfirst){string spath;in>>spath>>beam_width>>frontier_bytes;if(!in)throw runtime_error("missing S/beam");
   size_t sz=0,power=1;for(int k=1;k<=5;++k){power*=27;sz+=power;}slp.resize(sz);
   ifstream sf(spath,ios::binary);sf.read((char*)slp.data(),slp.size()*sizeof(double));if(!sf)throw runtime_error("bad S model");}
  if(!ok)''')
s=s.replace('o<<"{\\\"q\\\":[";','if(!slp.empty())o<<"{\\\"S_unknown_mean\\\":"<<fullS(e.text)<<",";else o<<"{";o<<"\\\"q\\\":[";')
s=s.replace('  o<<"{\\\"distinct_texts', '  o<<"{\\\"index_bytes\\\":"<<index_bytes<<",\\\"catalogue_rows\\\":"<<catalogue.size()<<",\\\"indexed_queries\\\":"<<indexed_queries<<",\\\"indexed_candidates\\\":"<<indexed_candidates<<",\\\"audit_samples\\\":"<<audit_samples<<",\\\"frontier_cap\\\":"<<frontier_cap<<",\\\"frontier_peak\\\":"<<frontier_peak<<",\\\"beam_pruned\\\":"<<beam_pruned<<",\\\"distinct_texts')
# Differential propagation, comparing every domain after each child decision.
s=s.replace(' bool propagate(){',' bool propagate_impl(){',1)
audit=r'''
 bool audit=false;uint64_t audit_samples=0;
 bool propagate(){return propagate_impl();}
 // Compare the entire domain array at each changed letter-propagator boundary.
 // This checks every modified primitive step of the same en75 DFS trace,
 // rather than rescanning unchanged constraints in 1000 separate closures.
 bool perm(int p){
  if(!audit||p>=a)return perm_impl(p);
  bool single=true;for(int r=0;r<n;++r)single&=pc(d[ix(p,r)])==1;
  if(single)return perm_impl(p);
  auto initial=d;auto tq=queue;auto td=dirty;auto tt=trail;auto th=head;
  indexed=true;bool ok=perm_impl(p);auto expected=d;auto eq=queue;auto ed=dirty;auto et=trail;auto eh=head;
  d=initial;queue=tq;dirty=td;trail=tt;head=th;indexed=false;
  bool oldok=perm_impl(p);
  if(oldok!=ok||d!=expected||queue!=eq||dirty!=ed||head!=eh)throw runtime_error("INDEX DOMAIN MISMATCH");
  indexed=true;d=std::move(expected);queue=std::move(eq);dirty=std::move(ed);trail=std::move(et);head=eh;
  ++audit_samples;if(audit_samples>=1000){output();throw Stop();}
  return ok;
 }
'''
s=s.replace(' bool perm(int p){',' bool perm_impl(int p){',1)
s=s.replace(' int fixed(){',audit+'\n int fixed(){')
s=s.replace('if(argc==4)s.branch_all=string(argv[3])!="keys";', 'if(argc==4){string mode=argv[3];s.branch_all=false;s.bestfirst=mode=="best";s.indexed=mode!="unindexed";s.audit=mode=="audit";}')
s=s.replace('o<<"{\\\"index_bytes', 'o<<"{\\\"reference_cache_hits\\\":"<<reference_cache_hits<<",\\\"reference_cache_misses\\\":"<<reference_cache_misses<<",\\\"index_bytes')
(R/'scripts/ix83_1375_refill.cpp').write_text(s)
