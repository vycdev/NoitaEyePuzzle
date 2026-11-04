"""Closing source audit using committed permitted metadata, never runtime answers."""
from fs1020_common import *
import re

def main():
    sources=read(R/'SOURCES1020.json')['books'];ids={b['id']for b in sources};hashes={b[k]for b in sources for k in ['raw_sha256','normalized_sha256']}
    rows=[];matches=[];unavailable=[]
    names=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main'],text=True).splitlines()
    for p in names:
        fn=Path(p).name.upper()
        if not p.startswith('results/')or'/generated/'in p or not fn.endswith('.JSON'):continue
        steps=[s for s in [1004,*range(1006,1020)]if str(s)in p]
        if not steps or not any(t in fn for t in ['SOURCE','RESERV','FRESHNESS','PINS','FREEZE']):continue
        if 1013 in steps:
            path=LANE3/p
            if not path.exists():unavailable.append(dict(path=p,reason='Not present at allowed lane3 path'));continue
            raw=path.read_bytes();origin='read-only lane3'
        else:raw=subprocess.check_output(['git','show','origin/main:'+p]);origin='committed origin/main'
        try:obj=json.loads(raw)
        except ValueError:continue
        rows.append(dict(path=p,origin=origin,sha256=hashlib.sha256(raw).hexdigest()))
        def walk(z,trail=()):
            if isinstance(z,dict):
                for k,v in z.items():walk(v,trail+(str(k),))
            elif isinstance(z,list):
                for i,v in enumerate(z):walk(v,trail+(str(i),))
            else:
                bid=(type(z)is int and z in ids)or(isinstance(z,str)and z.isdigit()and int(z)in ids)
                hashed=isinstance(z,str)and bool(set(re.findall(r'[0-9a-f]{64}',z))&hashes)
                embedded=isinstance(z,str)and any(re.search(r'(?:/ebooks/|/epub/|\bpg|\btext|A27_|A30_|book_)'+str(i)+r'(?!\d)',z,re.I)for i in ids)
                if not(bid or hashed or embedded):return
                field='.'.join(trail);context=(p+' '+field).lower()
                inherited=any(t in context for t in ['freshness','candidate','catalog','excluded','inventory','reserved_or_used','all_reserved','all_used'])
                matches.append(dict(path=p,field=field,value=z,classification='INHERITED_OR_CANDIDATE_MENTION'if inherited else'SOURCE_OR_RESERVATION_MATCH'))
        walk(obj)
    direct=[m for m in matches if m['classification']=='SOURCE_OR_RESERVATION_MATCH']
    write(R/'FRESHNESS_CLOSE1020.json',dict(origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),metadata=rows,matches=matches,direct_matches=direct,no_direct_source_collision=not direct,unavailable=unavailable,selected_ids=sorted(ids),scope='Every scalar/path/hash mention is scanned, including id/bid fields the initial prospective exclusion helper did not classify. Global catalogues and inherited freshness unions remain mentions, not proof of consumed source data. All1013 contents are read only at lane3 paths. No historical answer or generated runtime result is inspected.'))
    checkpoint('freshness_close_checkpoint',metadata=len(rows),direct_matches=len(direct),inherited_matches=len(matches)-len(direct),unavailable=len(unavailable))
if __name__=='__main__':main()
