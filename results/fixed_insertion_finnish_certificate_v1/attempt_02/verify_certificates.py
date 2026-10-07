import base64, hashlib, json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SCREEN=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_finnish_screen_v2')
OUT=HERE
MOD=3

def load(name):
    return json.loads((SCREEN/name).read_text(encoding='utf-8'))

def add_scaled(a,b,scale):
    out=a.copy()
    for key,value in b.items():
        v=(out.get(key,0)+scale*value)%MOD
        if v: out[key]=v
        else: out.pop(key,None)
    return out

def scale_dict(a,scale):
    return {key:(value*scale)%MOD for key,value in a.items() if (value*scale)%MOD}

def pattern_rows(pattern,events,n):
    reps={}
    rows=[]
    # A row for every event after the first in its equality class: coeff(event)-coeff(representative).
    for event_index,klass in enumerate(pattern):
        if klass not in reps:
            reps[klass]=event_index
            continue
        ref=reps[klass]
        a=events[event_index]['coefficients']; b=events[ref]['coefficients']
        if len(a)!=n or len(b)!=n: raise ValueError('event coefficient width mismatch')
        row={j:(a[j]-b[j])%MOD for j in range(n) if (a[j]-b[j])%MOD}
        rows.append((event_index,ref,row))
    return rows

def unit_certificate(rows,n):
    # Sparse scalar Gaussian elimination over F3, with exact row-combination provenance.
    basis={}
    for row_index,(_event,_ref,original) in enumerate(rows):
        row=original.copy(); combo={row_index:1}
        while row:
            pivot=min(row)
            if pivot not in basis:
                inv=1 if row[pivot]==1 else 2
                basis[pivot]=(scale_dict(row,inv),scale_dict(combo,inv))
                break
            b,bcombo=basis[pivot]
            factor=row[pivot]
            row=add_scaled(row,b,-factor)
            combo=add_scaled(combo,bcombo,-factor)
    for target_col in range(n):
        target={target_col:1}; combo={}
        while target:
            pivot=min(target)
            if pivot not in basis: break
            b,bcombo=basis[pivot]
            factor=target[pivot]
            target=add_scaled(target,b,-factor)
            combo=add_scaled(combo,bcombo,factor)
        if not target:
            # Recompute certificate directly against the original rows.
            check={}
            for ri,weight in combo.items(): check=add_scaled(check,rows[ri][2],weight)
            if check!={target_col:1}: raise AssertionError(('certificate mismatch',target_col,check))
            return target_col,sorted([[ri,weight] for ri,weight in combo.items()])
    return None

def main():
    events_doc=load('EVENTS.json'); events=events_doc['events']; n=events_doc['dimension']
    kernels=load('KERNELS.json')
    certs=[]; unsupported=[]
    for kernel in kernels:
        pattern=list(base64.b64decode(kernel['pattern_base64']))
        if len(pattern)!=len(events): raise ValueError(('pattern length',kernel['id']))
        rows=pattern_rows(pattern,events,n)
        cert=unit_certificate(rows,n)
        if cert is None:
            unsupported.append(kernel['id'])
            certs.append({'kernel_id':kernel['id'],'row_count':len(rows),'certificate_status':'NO_UNIT_ROW_FOUND'})
        else:
            column,terms=cert
            certs.append({'kernel_id':kernel['id'],'row_count':len(rows),'certificate_status':'UNIT_ROWSPACE','forced_zero_column':column,'forced_zero_label':events_doc['labels'][column],'terms':terms})
    verdicts={entry['id']:entry['verdict'] for entry in kernels}
    coverage=[]
    all_ids=set()
    for name in ['finnish_letters_verdicts.json','finnish_spaces_verdicts.json','folded_ascii_letters_verdicts.json','folded_ascii_spaces_verdicts.json']:
        cases=load(name)
        ids=[case[3] for case in cases]
        if any(type(kid) is not int or kid not in verdicts for kid in ids): raise AssertionError((name,'invalid kernel reference'))
        if any(verdicts[kid]['status']!='EXCLUDED' for kid in ids): raise AssertionError((name,'non-EXCLUDED saved verdict'))
        all_ids.update(ids)
        coverage.append({'policy_file':name,'case_count':len(cases),'distinct_kernel_ids':len(set(ids)),'all_saved_verdicts_excluded':True})
    cert_by_id={c['kernel_id']:c for c in certs}
    case_ids=set(all_ids)
    if case_ids-set(cert_by_id): raise AssertionError('case references missing certificate record')
    certified={c['kernel_id'] for c in certs if c['certificate_status']=='UNIT_ROWSPACE'}
    result=load('RESULT.json')
    summary={'status':'COMPLETE' if not unsupported else 'PARTIAL_UNSUPPORTED','screen_status':result['status'],'source_candidate_total':result['total_candidates'],'distinct_kernel_patterns':len(kernels),'screen_case_kernel_ids':len(case_ids),'certified_kernel_patterns':len(certified),'unsupported_kernel_patterns':unsupported,'coverage':coverage,'certificate_logic':'For each certified pattern, recorded F3 row weights directly sum its event-equality difference rows to e_j; hence every modular kernel vector has x_j=0 and cannot be a sign vector. No claim of integer-solution status is made.'}
    (OUT/'attempt_02'/'CERTIFICATES.json').write_text(json.dumps(certs,separators=(',',':'))+'\n',encoding='utf-8')
    (OUT/'attempt_02'/'RESULT.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
