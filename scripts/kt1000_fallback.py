"""Feasibility of the requested A1/A30 fallback; no consumer or Eye calls."""
from kt1000_common import *
from kt1000_menu import census
from kt1000_tree_recount import census as independent

def main():
    clock('fallback_before');out=[]
    shape=[max(a,b)for a,b in zip(SHAPES['A4'],SHAPES['A1'])]
    for lang in ['fi','en']:
        rows=read(G/f'windows_{lang}_30.json');c=census(rows,shape);r=independent(rows,shape)
        assert c['total']==r['total']
        original=read(G/f'menu_{lang}_{30 if lang=="fi" else 27}.json')['real'];lookup={x['line']:x for x in rows};entries=[];seen=set();dropped=0
        for e in original:
            if any(len(lookup[i]['text'])<n for i,n in zip(e['lines'],shape)):dropped+=1;continue
            strings=[lookup[i]['text'][:n]for i,n in zip(e['lines'],SHAPES['A1'])]
            if tuple(strings)in seen:continue
            seen.add(tuple(strings));entries.append(dict(id=e['id'],lines=e['lines'],prefixes=strings))
        write(G/f'fallback_menu_{lang}_30.json',entries)
        # EN has identical characters under A27 and A30. The Hiawatha absence
        # of even one20fork triple also rules out every longer-window variant.
        decoy=read(R/'TREE_RECOUNT1000.json')['rows'];d=next(x for x in decoy if x['language']==lang and x['kind']=='decoy')
        assert d['total']==0
        out.append(dict(language=lang,A=30,model='M61_A1',shape=SHAPES['A1'],letters=211,source_positional_counts=c,original_entries=len(original),eligible_entries=len(entries),too_short=dropped,deduplicated=len(original)-dropped-len(entries),decoys=0,required_decoys=math.ceil(len(entries)/10),menu_sha256=sha(G/f'fallback_menu_{lang}_30.json'),label='TREE_INCOMPATIBLE'if not c['total']else'NOT_ADMITTED_DECOY_SHORTAGE',fresh_gate_calls=0,eye_calls=0))
    write(R/'FALLBACK1000.json',dict(rows=out,scope='Task same-tuples fallback checked for both source languages cast into A30. Original rule explicitly named Finnish; the additional English feasibility check is not a new admitted arm or a replacement search.',null_or_gate_generated=False,eye_access=False))
    clock('fallback_checkpoint',rows=out)
if __name__=='__main__':main()
