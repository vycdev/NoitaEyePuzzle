import base64, json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SCREEN=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_finnish_screen_v2')
MOD=3

def load(name): return json.loads((SCREEN/name).read_text(encoding='utf-8'))
def add_scaled(a,b,scale):
    out=a.copy()
    for key,value in b.items():
        v=(out.get(key,0)+scale*value)%MOD
        if v: out[key]=v
        else: out.pop(key,None)
    return out
def scale_dict(a,scale): return {k:(v*scale)%MOD for k,v in a.items() if (v*scale)%MOD}
def pattern_rows(pattern,events,n):
    reps={}; rows=[]
    for event_index,klass in enumerate(pattern):
        if klass not in reps: reps[klass]=event_index; continue
        ref=reps[klass]; a=events[event_index]['coefficients']; b=events[ref]['coefficients']
        if len(a)!=n or len(b)!=n: raise ValueError('coefficient width mismatch')
        row={j:(a[j]-b[j])%MOD for j in range(n) if (a[j]-b[j])%MOD}
        rows.append((event_index,ref,row))
    return rows
def verify(rows,column,terms):
    total={}
    for ri,weight in terms: total=add_scaled(total,rows[ri][2],weight)
    return total=={column:1}
def unit_certificate(rows,n):
    # Direct sparse unit rows are certificates; otherwise use independent sparse scalar elimination.
    for ri,(_event,_ref,row) in enumerate(rows):
        if len(row)==1:
            column,value=next(iter(row.items())); weight=1 if value==1 else 2
            terms=[[ri,weight]]
            if not verify(rows,column,terms): raise AssertionError(('singleton certificate',column,ri))
            return column,terms
    basis={}
    for row_index,(_event,_ref,original) in enumerate(rows):
        row=original.copy(); combo={row_index:1}
        while row:
            pivot=min(row)
            if pivot not in basis:
                inv=1 if row[pivot]==1 else 2
                basis[pivot]=(scale_dict(row,inv),scale_dict(combo,inv)); break
            b,bcombo=basis[pivot]; factor=row[pivot]
            row=add_scaled(row,b,-factor); combo=add_scaled(combo,bcombo,-factor)
    for column in range(n):
        target={column:1}; combo={}
        while target:
            pivot=min(target)
            if pivot not in basis: break
            b,bcombo=basis[pivot]; factor=target[pivot]
            target=add_scaled(target,b,-factor); combo=add_scaled(combo,bcombo,factor)
        if not target:
            terms=sorted([[ri,weight] for ri,weight in combo.items()])
            if not verify(rows,column,terms): raise AssertionError(('certificate mismatch',column))
            return column,terms
    return None
def save_exclusive(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f: json.dump(value,f,separators=(',',':')); f.write('\n')
def main():
    if not HERE.is_dir(): raise FileNotFoundError(f'output directory missing: {HERE}')
    cert_path=HERE/'CERTIFICATES.json'; result_path=HERE/'RESULT.json'
    if cert_path.exists() or result_path.exists(): raise FileExistsError('refusing to overwrite saved outputs')
    doc=load('EVENTS.json'); events=doc['events']; n=doc['dimension']; kernels=load('KERNELS.json')
    certs=[]; unsupported=[]
    for count,entry in enumerate(kernels,1):
        pattern=base64.b64decode(entry['pattern_base64'])
        if len(pattern)!=len(events): raise ValueError(('pattern length',entry['id']))
        rows=pattern_rows(pattern,events,n); cert=unit_certificate(rows,n)
        if cert is None: unsupported.append(entry['id'])
        else:
            column,weights=cert
            certs.append({'id':entry['id'],'coordinate':column,'weights':weights})
        if count%1000==0: print(f'processed {count}/{len(kernels)} patterns',flush=True)
    verdict_by_id={e['id']:e['verdict'] for e in kernels}; covered=set(); coverage=[]
    for name in ['finnish_letters_verdicts.json','finnish_spaces_verdicts.json','folded_ascii_letters_verdicts.json','folded_ascii_spaces_verdicts.json']:
        cases=load(name); ids=[case[3] for case in cases]
        if any(type(i) is not int or i not in verdict_by_id for i in ids): raise AssertionError((name,'invalid kernel id'))
        if any(verdict_by_id[i]['status']!='EXCLUDED' for i in ids): raise AssertionError((name,'saved verdict not excluded'))
        covered.update(ids); coverage.append({'policy_file':name,'cases':len(cases),'distinct_kernel_ids':len(set(ids)),'all_saved_excluded':True})
    cert_ids={c['id'] for c in certs}
    if covered-cert_ids: raise AssertionError(('uncertified case kernels',sorted(covered-cert_ids)[:20]))
    if set(verdict_by_id)-covered: raise AssertionError(('unreferenced kernel ids',sorted(set(verdict_by_id)-covered)[:20]))
    screen_result=load('RESULT.json')
    summary={'status':'COMPLETE' if not unsupported else 'PARTIAL_UNSUPPORTED','screen_status':screen_result['status'],'source_candidate_total':screen_result['total_candidates'],'distinct_kernel_patterns':len(kernels),'covered_kernel_ids':len(covered),'unit_certificates':len(certs),'unsupported_kernel_ids':unsupported,'coverage':coverage,'certificate_row_convention':'Constraint row r is the r-th event in event order after its first occurrence in the pattern byte; zero difference rows are retained. Each weight list directly sums these rows to the unit vector at coordinate.'}
    save_exclusive(cert_path,certs); save_exclusive(result_path,summary)
    print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__': main()
