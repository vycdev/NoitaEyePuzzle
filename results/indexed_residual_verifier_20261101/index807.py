"""Exact suffix-array/LCP candidate index, plus output-local provenance discovery."""
from common807 import canonical,sha,passing,finalizer
from core807 import reconstruct,numbered_provenance,same,graph,require,Reject

class CountedKey:
    __slots__=('pair','stats','name')
    def __init__(self,pair,stats,name):self.pair=pair;self.stats=stats;self.name=name
    def __lt__(self,other):
        self.stats[self.name]+=1
        return self.pair<other.pair

class SuffixIndex:
    def __init__(self,bodies):
        text=[];owner=[];offset=[];remaining=[]
        for i,b in enumerate(bodies):
            for p,c in enumerate(b):
                text.append(ord(c)+1);owner.append(i);offset.append(p);remaining.append(len(b)-p)
            # Unique separator cannot match any body byte or other separator.
            text.append(129+i);owner.append(-1);offset.append(-1);remaining.append(0)
        self.text=text;self.owner=owner;self.offset=offset;self.remaining=remaining
        n=len(text);sa=list(range(n));rank=text[:];h=1
        self.ops=dict(index_n=n,sa_rounds=0,sa_sort_items=0,sa_sort_comparisons=0,sa_rank_equality_tests=0,
                      bucket_sort_comparisons=0,lcp_byte_comparisons=0,rmq_cells=0,lcp_queries=0)
        while h<n:
            self.ops['sa_rounds']+=1;self.ops['sa_sort_items']+=n
            sa.sort(key=lambda p:CountedKey((rank[p],rank[p+h] if p+h<n else -1),self.ops,'sa_sort_comparisons'))
            nxt=[0]*n
            for z in range(1,n):
                a,b=sa[z-1],sa[z]
                self.ops['sa_rank_equality_tests']+=1
                nxt[b]=nxt[a]+((rank[a],rank[a+h] if a+h<n else -1)!=(rank[b],rank[b+h] if b+h<n else -1))
            rank=nxt
            if n and rank[sa[-1]]==n-1:break
            h*=2
        self.sa=sa;self.rank=[0]*n
        for r,p in enumerate(sa):self.rank[p]=r
        lcp=[0]*n;k=0
        for p in range(n):
            r=self.rank[p]
            if r==0:k=0;continue
            q=sa[r-1]
            while p+k<n and q+k<n:
                self.ops['lcp_byte_comparisons']+=1
                if text[p+k]!=text[q+k]:break
                k+=1
            lcp[r]=k
            if k:k-=1
        self.lcp=lcp;self.table=[lcp];span=2
        while span<=n:
            prev=self.table[-1];half=span//2
            row=[min(prev[p],prev[p+half]) for p in range(n-span+1)]
            self.table.append(row);self.ops['rmq_cells']+=len(row);span*=2
        self.ops['rmq_cells']+=n

    def query(self,a,b):
        self.ops['lcp_queries']+=1
        x,y=sorted((self.rank[a],self.rank[b]));x+=1
        z=(y-x+1).bit_length()-1;span=1<<z
        return min(self.table[z][x],self.table[z][y-span+1])

    def runs(self,T):
        out=[];stats=dict(C=0,same_body_candidates=0,same_body_pairs_skipped=0,zero_offset_candidates=0,left_extendible_candidates=0,left_byte_comparisons=0,candidate_lcp_queries=0,buckets=0)
        n=len(self.sa);a=0
        while a<n:
            b=a+1
            while b<n and self.lcp[b]>=T:b+=1
            # Only body starts with T bytes remaining can participate. No slices.
            occ=[self.sa[z] for z in range(a,b) if self.owner[self.sa[z]]>=0 and self.remaining[self.sa[z]]>=T]
            if len(occ)>1:stats['buckets']+=1
            occ.sort(key=lambda u:CountedKey((self.owner[u],self.offset[u]),self.ops,'bucket_sort_comparisons'))
            groups=[]
            for u in occ:
                if not groups or self.owner[groups[-1][0]]!=self.owner[u]:groups.append([])
                groups[-1].append(u)
            for group in groups:stats['same_body_pairs_skipped']+=len(group)*(len(group)-1)//2
            # Every visited group pair has a nonempty Cartesian product, so
            # group-pair loop iterations are <=C. No B^2 or same-body scan.
            for x in range(len(groups)):
                for y in range(x+1,len(groups)):
                    for u in groups[x]:
                        for v in groups[y]:
                            stats['C']+=1
                            i,j=self.owner[u],self.owner[v];p,q=self.offset[u],self.offset[v]
                            if p==q:stats['zero_offset_candidates']+=1;continue
                            if p and q:
                                stats['left_byte_comparisons']+=1
                                if self.text[u-1]==self.text[v-1]:stats['left_extendible_candidates']+=1;continue
                            length=self.query(u,v);stats['candidate_lcp_queries']+=1
                            require(T<=length<=min(self.remaining[u],self.remaining[v]),'LCP boundary')
                            out.append([i,j,q-p,p,p+length])
            a=b
        stats.update(self.ops);stats['emitted_runs']=len(out)
        return sorted(out),stats

def scan(case,L,s):
    require(type(L) is int and L>=1 and type(s) is int and s>=0,'threshold')
    setup=reconstruct(case);T=L+s
    index=SuffixIndex(case['bodies']);runs,stats=index.runs(T)
    prov=numbered_provenance(case);fruns=[];context=[]
    stats.update(setup,provenance_pairs=0,donor_segments_in_qualifying_runs=0,eligible_but_trimmed=0,untrimmed_run_positions=0)
    for i,j,d,a,b in runs:
        stats['untrimmed_run_positions']+=b-a
        t=a
        while t<b:
            x,y=prov[i][t],prov[j][t+d];stats['provenance_pairs']+=1
            if not same(x,y):t+=1;continue
            begin=t;key=(x['donor'],x['column']-t);t+=1
            while t<b:
                x,y=prov[i][t],prov[j][t+d];stats['provenance_pairs']+=1
                if not same(x,y) or (x['donor'],x['column']-t)!=key:break
                t+=1
            stats['donor_segments_in_qualifying_runs']+=1
            alpha,beta=begin-a,b-t;retained=max(begin,a+s)
            if retained<t:context.append([i,j,d,begin,t,alpha,beta,retained,t])
            else:stats['eligible_but_trimmed']+=1
            if t-begin>=T:fruns.append([i,j,d,begin,t])
    result=graph(case,L,s,runs,sorted(fruns),sorted(context),stats)
    require(result['operations']['untrimmed_run_positions']==result['operations']['E']+s*len(runs),'U identity')
    require(stats['provenance_pairs']<=2*stats['untrimmed_run_positions'],'local provenance bound')
    require(stats['C']==stats['same_body_candidates']+stats['zero_offset_candidates']+stats['left_extendible_candidates']+len(runs),'candidate partition')
    require(stats['C']-stats['zero_offset_candidates']==result['operations']['E']-(L-1)*len(runs),'candidate window identity')
    return result

def build(case,L,s,identity):
    result=scan(case,L,s);missing=result['operations']['missing_provenance']>0
    state=passing();state['complete']=not missing
    return dict(schema='indexed-incidence-v1',id=identity,input_sha256=sha(case),L=L,s=s,mode='FULL',
                graph_complete=True,metadata_complete=not missing,bound_kind='EXACT_KNOWN_BYTES',label=finalizer(state),**result)

def verify(case,cert):
    require(cert.get('schema')=='indexed-incidence-v1','schema')
    require(canonical(build(case,cert['L'],cert['s'],cert['id']))==canonical(cert),'complete reconstruction')
    return cert
def decision(case,cert,state=None):
    st=passing() if state is None else dict(state)
    try:
        verify(case,cert);st['complete']=st['complete'] and cert['metadata_complete']
    except (ValueError,KeyError,TypeError,IndexError,AssertionError):st['controls']=False
    return dict(label=finalizer(st),state=st)
