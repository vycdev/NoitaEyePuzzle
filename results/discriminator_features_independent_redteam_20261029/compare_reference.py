"""Compare sealed independent values to the late reference; never modify either."""
import csv,json,math,struct,sys
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
from pipeline import NAMES

MASK=(1<<64)-1
def ordered(x):
    b=struct.unpack('>Q',struct.pack('>d',x))[0]
    return (~b&MASK) if b>>63 else b|(1<<63)
def numeric(x):return float(Fraction(*x)) if isinstance(x,list) else float(x)
def close(a,b):return abs(a-b)<=1e-12+1e-12*max(abs(a),abs(b))
def main(independent,reference,validator,outdir):
    root=Path(outdir);rows=[];arms=[];semantic=Counter();arm_counts=Counter();view_counts=Counter();cross=Counter();ref_invariance=Counter();window_mismatch=0;witness={};pcount=0
    for name in NAMES:rows.append(dict(name=name,comparisons=0,exact_integer=0,exact_integer_total=0,numeric_agreement=0,floating_only=0,semantic=0,max_abs=0.,max_rel=0.,max_ulp=0))
    with open(independent) as a,open(reference) as b,open(validator) as c:
        for line1,line2,line3 in zip(a,b,c,strict=True):
            data=json.loads(line1)['payload'];ref=json.loads(line2);meta=json.loads(line3);assert data['id']==ref['id']==str(pcount)
            arm=meta['id'];arms.append(arm);pcount+=1
            expected_windows=sorted(data['original']['windows'])
            for ws in ref['windows']:
                if sorted(ws)!=expected_windows:window_mismatch+=1
            for side in ('original','renamed'):
                for vi,(own,foreign) in enumerate(zip(data[side]['views'],ref[side],strict=True)):
                    assert len(foreign)==len(NAMES)
                    for i,(x,y) in enumerate(zip(own['values'],foreign,strict=True)):
                        z=numeric(x);y=float(y);assert math.isfinite(z) and math.isfinite(y)
                        rec=rows[i];rec['comparisons']+=1
                        if isinstance(x,int):
                            rec['exact_integer_total']+=1;rec['exact_integer']+=int(y==x)
                        delta=abs(z-y);rel=delta/max(abs(z),abs(y)) if max(abs(z),abs(y)) else 0.;ulp=abs(ordered(z)-ordered(y))
                        rec['max_abs']=max(rec['max_abs'],delta);rec['max_rel']=max(rec['max_rel'],rel);rec['max_ulp']=max(rec['max_ulp'],ulp)
                        if close(z,y):
                            rec['numeric_agreement']+=1;rec['floating_only']+=int(delta!=0)
                            if delta:cross[('floating_only',NAMES[i],arm,str(vi-1))]+=1
                        else:
                            name=NAMES[i];rec['semantic']+=1;semantic[name.split('.')[0]]+=1;arm_counts[arm]+=1;view_counts[str(vi-1)]+=1;cross[('semantic',name,arm,str(vi-1))]+=1
                            witness.setdefault(name,{'packet':data['id'],'arm':arm,'drop':vi-1,'side':side,'own':x,'reference':y,'absolute_error':delta,'relative_error':rel,'ulp_error':ulp,'sufficient':own['sufficient']})
            for vi,(x,y) in enumerate(zip(ref['original'],ref['renamed'],strict=True)):
                for name,v,w in zip(NAMES,x,y,strict=True):
                    if not close(v,w):ref_invariance[name]+=1
    assert pcount==512
    with (root/'FEATURE_ERRORS.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    summary={'packets':pcount,'views':5120,'renamed_views':5120,'feature_comparisons':sum(x['comparisons'] for x in rows),'numerical_agreements':sum(x['numeric_agreement'] for x in rows),'floating_only_differences':sum(x['floating_only'] for x in rows),'semantic_discrepancies':sum(x['semantic'] for x in rows),'exact_integer_agreements':sum(x['exact_integer'] for x in rows),'exact_integer_comparisons':sum(x['exact_integer_total'] for x in rows),'semantic_by_block':dict(semantic),'semantic_by_arm':dict(arm_counts),'semantic_by_view':dict(view_counts),'reference_relabelling_discrepancies':dict(ref_invariance),'detector_window_catalogue_disagreements':window_mismatch,'witness_features':list(witness)}
    (root/'REFERENCE_COMPARISON.json').write_text(json.dumps(summary,indent=2)+'\n')
    (root/'generated/feature_arm_view_errors.json').write_text(json.dumps([{'kind':k,'feature':a,'arm':b,'drop':int(c),'differences':v,'denominator':128} for (k,a,b,c),v in sorted(cross.items())],separators=(',',':'))+'\n')
    (root/'generated/reference_witnesses.json').write_text(json.dumps(witness,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main(*sys.argv[1:])
