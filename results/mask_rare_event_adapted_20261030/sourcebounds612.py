"""Exact integer source-path bounds; iid conversion explicitly not physical proof."""
from bridge612 import *

def adjacency(book):
    A=book.A;cf=book.cdfs[3];counts=np.diff(cf.astype(np.int64),axis=1,prepend=np.zeros((len(cf),1),dtype=np.int64));left=[];right=[]
    for c,row in enumerate(counts):
        original=np.flatnonzero(row).tolist();left.append([(c%(A*A))*A+a for a in original])
        union=original
        if len(original)==1:
            a=original[0]
            for order in (2,1,0):
                ctx=c%(A**order);v=book.cdfs[order][ctx];co=np.diff(v.astype(np.int64),prepend=0);pool=np.flatnonzero(co).tolist()
                if any(b!=a for b in pool):union=sorted(set(original+pool));break
        right.append([(c%(A*A))*A+a for a in union])
    return left,right

def advance(v,adj,n):
    for _ in range(n):
        nxt={}
        for c,w in v.items():
            for j in adj[c]:nxt[j]=nxt.get(j,0)+w
        v=nxt
    return v

def run():
    clock('source_integer_bounds_start');bs=audit();out=[]
    deadline=START['epoch']+209.53995394706726+1800
    for b in bs:
        if time.time()>deadline-60:break
        left,right=adjacency(b);r=[1]*len(right)
        for _ in range(4):r=[sum(r[j] for j in row) for row in right]
        for u in range(16):
            if bs[u%len(bs)].meta['book']!=b.meta['book']:continue
            op,_=b.opening(612001000+u);c=b.context(op)
            lower=sum(advance({c:1},left,25).values())
            v={c:r[c]};v=advance(v,left,8);v={cx:w*r[cx] for cx,w in v.items()};v=advance(v,left,17);upper=sum(v.values())
            q=(1/83)**17*(82/83)**8
            out.append(dict(unit=u,book=b.meta['book'],language=b.meta['language'],source_paths_lower=str(lower),source_paths_upper=str(upper),iid_expected_paths_bounds=[lower*q,upper*q],iid_expected_paths_log10_bounds=[math.log10(lower)+math.log10(q),math.log10(upper)+math.log10(q)]))
        clock('source_integer_bounds_book',book=b.meta['book'])
    out.sort(key=lambda x:x['unit']);save(P/'SOURCE_PATH_BOUNDS.json',dict(rows=out,proof='Each left word has at least one admissible unequal-right path by frozen backoff. For an upper bound, right adjacency is the union over excluded left letters, giving Rstar4(context) possible right words per edit burst. Before each burst the contexts agree after the previous shared gap. Multiply starting weights by Rstar4, then transfer left context4ticks, shared4ticks, another Rstar4 and left17ticks. Integer arithmetic is exact; ignores exclusion dependencies only in the safe upper direction.',iid_qualification='Multiplication by iid benchmark is an assumption-based reference, not a physical persistent-key support certificate.'))
    # Tighten only genuinely valid physical count upper bounds; do not use iid arithmetic to classify.
    c=json.loads((P/'CENSUS_RESULT.json').read_text());lookup={r['unit']:r for r in out}
    for row in c['T1']['rows']:
        if row['capped'] and row['unit'] in lookup:row['certified_count_upper']=lookup[row['unit']]['source_paths_upper']
    upper_numerator=sum(int(r['certified_count_upper']) for r in c['T1']['rows']);upper=math.nextafter(upper_numerator/16,math.inf);c['T1']['expected_paths_upper_exact_fraction']=[str(upper_numerator),16];c['T1']['empirical_expected_paths_interval'][1]=upper;c['T1']['outer_units_for_one_expected_path_interval'][0]=1/upper if upper else None
    save(P/'CENSUS_RESULT.json',c);clock('source_integer_bounds_complete')
if __name__=='__main__':run()
