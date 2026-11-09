"""Complete the reservation-name audit without changing a plant or old freeze."""
from cf1232_common import *
from cf1232_stage0 import norm,git_blobs
def main():
    clock('reservation_scope_recheck');old=read(G/'reservation_audit.json');rev=old['revision'];paths=subprocess.check_output(['git','ls-tree','-r','--name-only',rev],text=True).splitlines();prior={p['path']for p in old['metadata']}
    proper=[p for p in paths if re.search(r'(?:^|_)RESERVATIONS?(?:[_0-9.]|$)',Path(p).name) and Path(p).suffix=='.json'];missing=[p for p in proper if p not in prior]
    nums=set(old['numeric_union']);strings=set(old['strings']);titles=set(old['titles']);intervals=list(old['seed_intervals']);meta=[]
    def visit(x,k=''):
        if isinstance(x,dict):
            for a,b in x.items():visit(b,a)
        elif isinstance(x,list):
            if len(x)==2 and all(type(a)==int for a in x) and min(x)>100000 and x[0]<=x[1]:intervals.append(x)
            for a in x:visit(a,k)
        elif type(x)==int and 0<x<100000:nums.add(x)
        elif isinstance(x,str):
            strings.add(x)
            if 'title'in k.lower():titles.add(norm(x))
            for z in re.findall(r'(?:/ebooks/|/epub/|PG)(\d+)',x):nums.add(int(z))
    for p,raw in git_blobs(rev,missing):visit(json.loads(raw));meta.append(dict(path=p,bytes=len(raw),sha256=sha(raw)))
    selected=read(R/'SOURCES1232.json')['books'];checks=[]
    for b in selected:checks.append(dict(book=b['book'],title=b['title'],ID_disjoint=b['book'] not in (nums if type(b['book'])==int else strings),title_disjoint=norm(b['title'])not in titles))
    seeds=read(R/'RESERVATIONS1232.json')['seeds'];seed_disjoint=all(b<c or d<a for a,b in seeds.values()for c,d in intervals)
    good=all(x['ID_disjoint']and x['title_disjoint']for x in checks)and seed_disjoint
    write(G/'reservation_audit_complete.json',dict(revision=rev,metadata=old['metadata']+meta,numeric_union=sorted(nums),strings=sorted(strings),titles=sorted(titles),seed_intervals=intervals))
    dump('RESERVATION_SCOPE_RECHECK1232',dict(utc=utc(),status='DISJOINT'if good else'COLLISION',original_revision=rev,original_files=len(prior),additional_files=len(meta),complete_files=len(prior|set(proper)),additional_metadata=meta,checks=checks,seeds_disjoint=seed_disjoint,completed_audit=pin(G/'reservation_audit_complete.json'),scope_correction='Original prefix regex omitted5embedded-name reservation supplements. This post-plant audit checks every such committed metadata file at the ORIGINAL pre-plant revision, including1230/1231reservations already present then. All original seeds,sources,plants and outputs remain unchanged. No recovery gate ran or receives retrospective credit.',freshness_result_applies_to_existing_controls=good,source_collision_invalidates_freshness_if_present=not good))
    assert good,checks
    checkpoint('reservation scope correction:265metadata files, all4sources and seeds disjoint')
if __name__=='__main__':main()
