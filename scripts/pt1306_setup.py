"""Rebuild PDTIES public geometry and restore its pinned public source bodies.

For an archival replay keep the committed protocol/receipts. A new experiment
needs new owned output paths and a new START; do not overwrite frozen receipts.
"""
from pt1306_common import *
import html,urllib.request

def run():
    clock('setup_before')
    ct=eye();rows=[]
    for i,j,d in PAIRS:
        assert lcp(ct[i],ct[j])==d
        for t in range(d,min(L[i],L[j])):
            if ct[i][t]==ct[j][t]:rows.append(dict(i=i,j=j,position=t,glyph=ct[i][t],L=d,distance=t-d))
    old=read(ROOT/'results/postdivtext_1274_20261110/TIES.json')['cells'];assert len(rows)==len(old)==98
    for x,y in zip(rows,old):assert all(x[k]==y[k] for k in x)
    br=geometry()['S3'];assert partition(L,br['fixed_background']+br['retained_copy_equalities'])==br['classes'];assert len(br['classes'])==651
    ci={tuple(c):k for k,g in enumerate(br['classes']) for c in g};edges=list(br['fixed_background'])
    for w in br['windows']:edges.extend([[[w['i'],w['s']+k],[w['j'],w['t']+k]] for k in range(w['n'])])
    full=partition(L,edges)
    with (G/'geometry.txt').open('w') as f:
        f.write(str(len(full))+'\n')
        for gr in full:f.write(str(len(gr))+' '+' '.join(str(OFF[b]+t) for b,t in gr)+'\n')
        f.write(str(len(br['edit_cells']))+' '+' '.join(str(OFF[b]+t) for b,t in br['edit_cells'])+'\n')
        for b,t in CELLS:f.write(f'{ci[b,t]} {int(len(br["classes"][ci[b,t]])>1)}\n')
    write(G/'replayed_cells.json',rows)
    op=partition(L,[[[i,t],[j,t]] for i,j,d in PAIRS for t in range(d)]);oi={tuple(c):k for k,g in enumerate(op) for c in g}
    bg=partition(L,br['fixed_background']);bi={tuple(c):k for k,g in enumerate(bg) for c in g}
    annotations=[dict(x,left_class=ci[x['i'],x['position']],right_class=ci[x['j'],x['position']],already_tied=ci[x['i'],x['position']]==ci[x['j'],x['position']],already_opening=oi[x['i'],x['position']]==oi[x['j'],x['position']],already_background=bi[x['i'],x['position']]==bi[x['j'],x['position']]) for x in rows]
    dump('EYE_REPLAY',dict(exact98=True,primary=primary(ct),allH16=sum(x['distance']<16 for x in rows),already_same_class=sum(x['already_tied'] for x in annotations),cells=annotations))
    # Restore only explicitly reserved public source URLs; require exact body pins.
    if (R/'SOURCES.json').exists():
        for b in read(R/'SOURCES.json')['books']:
            p=ROOT/b['body']['path']
            if not p.exists():
                raw=ROOT/b['raw']['path']
                if not raw.exists():
                    req=urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (public prose puzzle replay)'})
                    raw.write_bytes(urllib.request.urlopen(req,timeout=30).read())
                s=raw.read_text(encoding='utf-8-sig')
                if b['language']=='en':
                    lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;p.write_text(s[lo.end():hi.start()])
                else:
                    ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25];p.write_text('\n\n'.join(ps)+'\n')
            assert pin(p)==b['body'],('PUBLIC_BODY_PIN_CHANGED',b['id'])
    clock('setup_checkpoint',cells=98,classes=651)
if __name__=='__main__':run()
