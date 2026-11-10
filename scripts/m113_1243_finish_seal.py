"""Metadata-only completion after tail0's duplicate-UTC receipt error."""
from m113_1243_ctail import *
from m113_1243_cliterals import trials as glyph_trials
def main(j):
    setup();clock('finish_sealed_tail'+str(j));spec=readspec(j);d=spec['design'];seal=read(R/(tag(j)+'_ACTUAL_SEAL1243.json'));s=read(R/(tag(j)+'_PASS1243.json'))['review'];rb.prepare();s['actual_rows']=grade_cases(d,seal['rows']);s['Eye']='COMPLETE'if all(r['status']=='COMPLETE'for r in s['actual_rows'])else'PARTIAL_CAP';s['Eye_legal_keys']=s['actual_rows'][0]['legal_count'];s['gate']='PASS';eye=getct(read(G/'actual_cases.json')[0]);lit=[]
    for word in read(R/'MARATHON1243.json')['literal_keys']:
        if word.isdigit():key=int(word)%d['count']
        elif word=='glyph ascending':key=0
        elif word=='glyph descending':key=d['count']-1
        else:
            key=2166136261
            for v in word.encode('utf-8'):key=((key^v)*16777619)&0xffffffff
            key%=d['count']
        q=decode(d['recipe'],key,eye);r=dict(word=word,key=key,status=q['status'],cell=q.get('cell'),law=q.get('law'))
        if q['status']=='LEGAL':r.update(grade_one(d,eye,q),A27=rb.score(q['plaintext']),lexical=rb.lexical(q['plaintext']))
        lit.append(r)
    s['literals']=lit;s['glyph_order_literals']=glyph_trials(d,eye,decode,encode,data_cells,base_order);dump(tag(j)+'_FINAL1243',dict(s,utc=utc(),reconstructed_from_seal=True));dump('TAIL_RECEIPT_REPAIR1243',dict(utc=utc(),reason='dict(utc=...,**s)duplicated an existingutc field after every numerical actual call and literal trial had finished. Replace only receipt construction with dict(s,utc=...). Preserve all sealed native outputs; no native census or owner gate repeated.',seal=pin(R/(tag(j)+'_ACTUAL_SEAL1243.json')),replayed='Known returned keys verified again from sealed outputs;20deterministicliteralresults regenerated because their first metadata write failed. These are the same fixed hypotheses, not new exclusion coverage.',frozen_model_unchanged=True));checkpoint('finalize tail'+str(j)+' from sealed outputs without repeated key search');print('SEALED_TAIL_FINISHED',j,s['Eye_legal_keys'],flush=True)
if __name__=='__main__':main(int(sys.argv[1]))
