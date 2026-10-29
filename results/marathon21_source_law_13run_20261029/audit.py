from common import *
from study import score, finalizer, report_text, states, independent, verify_null
from physical import verify

def main():
    clock('4 before independent audit')
    for z in read('STUDY_SEAL.json')['pins']:assert pin(z['path'])==z,z['path']
    totals=dict(originals=0,nulls=0,characters=0,packet_scores=0,source_plans=0,run_spans=0)
    products=[];regroup=[]
    for name in ['rehearsal','screen']:
        qs=rows(GEN/(name+'_packets.jsonl'));ss=rows(GEN/(name+'_scores.jsonl'));by={(q['id'],q['trial']):q for q in qs}
        assert len(qs)==len(ss)
        for q,s in zip(qs,ss):
            assert json.loads(json.dumps(score(q)))==s;independent(q,s);totals['packet_scores']+=1
            if q['control']:verify_null(q,by[q['parent_id'],q['trial']]);totals['nulls']+=1;continue
            totals['originals']+=1;totals['characters']+=verify(q);totals['source_plans']+=1
            pt=q['pt'];plan=q['source_plan'];assert plan['anchor']==24 and plan['length']==48 and plan['not_key_conditioned']
            assert len(pt[0])==98 and len(pt[1])==102
            a,b=pt[0][24:72],pt[1][24:72];law=q['source_law']
            # Independent source-order reconstruction from direct slicing.
            expected=a[:]
            if law=='AS2':
                expected[0],expected[1]=a[1],a[0];expected[8],expected[9]=a[9],a[8]
            elif law=='ROT4':
                expected[:4]=a[1:4]+a[:1];expected[8:12]=a[9:12]+a[8:9]
            elif law=='WORD':
                n=plan['word_width'];expected=a[n:2*n]+a[:n]+a[2*n:]
            elif law=='MOVE8':expected=a[2:8]+a[:2]+a[8:]
            elif law=='DIST12':expected=a[10:12]+a[2:10]+a[:2]+a[12:]
            elif law=='BLOCK8':expected=a[4:8]+a[:4]+a[8:]
            else:raise AssertionError(law)
            assert b==expected and a[0]!=b[0]
            # Realized word-product equality: use inverse actions and both actual paths.
            k=q['key'];U=k['actions'];left=list(range(83));right=left[:]
            end=12 if law in ['AS2','ROT4','DIST12'] else 8 if law in ['MOVE8','BLOCK8'] else 2*plan['word_width']
            for x,y in zip(a[:end],b[:end]):left=[left[p] for p in U[x]];right=[right[p] for p in U[y]]
            xx=[states(k,t) for t in pt[:2]]
            assert (left==right)==(xx[0][24+end]['D']==xx[1][24+end]['D'])
            # The following common interval conjugates Delta and preserves support exactly.
            supports=[sum(x!=y for x,y in zip(xx[0][t]['D'],xx[1][t]['D'])) for t in range(24+end,72)]
            assert len(set(supports))==1
            products.append(dict(stage=name,id=q['id'],trial=q['trial'],edit_end=24+end,equal_word_products=left==right,tail_support=supports[0],same_source_tail=pt[0][24+end:72]==pt[1][24+end:72],source_choice_bits=plan['source_choice_bits'],attempts=plan['attempts']))
            totals['run_spans']+=len(s['spans'])
        zz=finalizer(ss,read(name.upper()+'_PROTOCOL.json')['arms'])
        if name=='rehearsal':
            assert report_text(zz,'Two-group throwaway serialized report')==(GEN/'rehearsal_report.md').read_text()
            save('REHEARSAL_FINALIZED.json',zz)
        else:assert zz==read(name.upper()+'.json')
        regroup.append(dict(stage=name,status='PASS',serialized_finalizer=True))
    toy=read('TOY.json');assert toy['mismatches']==toy['covariance_mismatches']==0
    for r in toy['rows']:
        assert r['count']>=r['mask'] and r['count']>=r['run13']
        if r['count']:
            assert r['mask_probability']==float(Fraction(r['mask'],r['count']))
            assert r['run_probability']==float(Fraction(r['run13'],r['count']))
        else:assert r['law']=='WORD' and r['A']==2
    save('SOURCE_PRODUCT_AUDIT.json',dict(status='PASS',rows=products,screen_pairs=len([x for x in products if x['stage']=='screen']),screen_product_mergers=sum(x['equal_word_products'] for x in products if x['stage']=='screen'),scope='One donor/action product per law-reader-group. LF4/K0 share actions, so paired reader rows are dependent. Same-tail support invariance exact; guards are ephemeral.'))
    save('AUDIT.json',dict(status='PASS',**totals,full_score_reconstruction=True,source_order_independent=True,source_tail_support_invariance=True,all_pins_unchanged=True,toy_rational_counts=True,regroup=regroup))
    clock('4 independent audit checkpoint')
if __name__=='__main__':main()
