"""Regenerate full-size public practice inputs; no Eye or original-answer read.

This is an input/answer recipe replay, not another solver call. Solver options
are copied from the exposed input packet; all ciphertext/crib/key/chart values
are rebuilt from the reserved public book and seed.
"""
from tk1234_controls import *
import argparse
def infer(tag,row):
    r=row.get('public_source_recipe')
    if r:return r['language'],r['seed'],r['role'],r['unrelated']
    cert=R/('NULL_CERT_'+tag+'.json')
    if cert.exists():
        d=read(cert)
        if 'language' in d and 'source_seed' in d:
            return d['language'],d['source_seed'],'panel',False
    m=re.fullmatch(r'probe_v(\d+)_(1[abc])(_hidden)?',tag)
    if m:return 'EN',1234001000000+100*int(m[1])+'abc'.index(m[2][-1]),'panel',False
    m=re.fullmatch(r'pilot_1([abc])',tag)
    if m:return 'EN',1234001000000+'abc'.index(m[1]),'panel',False
    m=re.fullmatch(r'native2_1a_(\d)',tag)
    if m:return ('EN','EN','FI','FI')[int(m[1])],1234002000100+int(m[1]),'panel',False
    if tag.startswith(('native_double_fault_','native_reset_fault_','native_odd_action_fault_','native_full_key_')):
        lang=tag[-2:];return lang,1234002009100+('EN','FI').index(lang),'panel',False
    m=re.fullmatch(r'(stage[12])_(swapnull|realizable_unrelated)_(EN|FI)',tag)
    if m:
        shift=10000 if m[1]=='stage2' else 0;i=('EN','FI').index(m[3]);return m[3],1234004000000+shift+(200 if m[2]=='realizable_unrelated' else 0)+i,'panel',m[2]=='realizable_unrelated'
    return None
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--destination',required=True);parser.add_argument('--receipt',default='INPUT_REPRODUCTION1234');args=parser.parse_args();dest=(ROOT/args.destination).resolve();assert dest.is_relative_to(G.resolve()) and not dest.exists();dest.mkdir(parents=True);os.environ['TK1234_REPRODUCING']='1';started=utc();clock('public_input_reproduction',True);rows=[];skipped=[]
    for rp in sorted(R.glob('CALL_*.json')):
        row=read(rp);tag=row['tag'];recipe=infer(tag,row)
        if recipe is None:skipped.append(tag);continue
        old=read(ROOT/row['input']['path'])
        if old.get('n',83)!=83:skipped.append(tag);continue
        lang,seed,role,unrelated=recipe;p,a=plant(lang,seed,role,unrelated);ct=p['ciphertext']
        if '_swapnull_' in tag:
            cert_path=R/('NULL_CERT_'+tag+'.json')
            null_seed=read(cert_path)['seed'] if cert_path.exists() else 1234004000100+(10000 if tag.startswith('stage2') else 0)+('EN','FI').index(lang)
            ct,cert=matched_null(ct,null_seed)
        elif tag.startswith('native_double_fault_'):ct=[r[:] for r in ct];ct[0][1]=ct[0][0]
        elif tag.startswith('native_reset_fault_'):
            b,c=next((b,c) for b in range(9) for c in range(b+1,9) if a['plaintext'][b][0]==a['plaintext'][c][0]);ct=[r[:] for r in ct];ct[c][0]=next(y for y in range(83) if y!=ct[b][0] and y!=ct[c][1])
        p['ciphertext']=ct
        if 'transport_links' in old:p=transport(p)
        if 'crib' in old:
            p['crib']=[[None if x is None else a['plaintext'][b][t] for t,x in enumerate(row0)] for b,row0 in enumerate(old['crib'])]
        if 'fixed_T' in old:
            p['fixed_T']=a['T']
            if tag.startswith('native_odd_action_fault_'):
                p['fixed_T']=[r[:] for r in a['T']];p['fixed_T'][1]=list(range(83));p['fixed_T'][1][1],p['fixed_T'][1][2]=p['fixed_T'][1][2],p['fixed_T'][1][1]
        if 'fixed_q' in old:p['fixed_q']=a['q']
        if 'fixed_key' in old:p['fixed_key']=dict(T=a['T'],q=a['q'])
        # Only configuration/phase-order metadata is retained from input. All
        # mechanical and source values above were regenerated independently.
        generated={'ciphertext','copies','transport_links','crib','fixed_T','fixed_q','fixed_key','q_order'}
        p.update({k:v for k,v in old.items() if k not in generated})
        if 'q_order' in old:
            counts=[[0]*83 for _ in range(83)]
            for cr,pr in zip(ct,p.get('crib',[])):
                for t,(y,x) in enumerate(zip(cr,pr)):
                    if x is not None:counts[y][(3*x+t)%83]+=1
            p['q_order']=[sorted(range(83),key=lambda s:(-count[s],s)) for count in counts]
        out=dest/(tag+'.json');write(out,p);actual=pin(out);assert actual['sha256']==row['input']['sha256'] and actual['bytes']==row['input']['bytes'],(tag,actual,row['input']);rows.append(dict(tag=tag,seed=seed,language=lang,input_sha256=actual['sha256']))
    dump(args.receipt,dict(utc=utc(),started=started,status='PASS',full_size_inputs=len(rows),rows=rows,skipped_small_model_or_unmapped=skipped,no_solver_calls=True,no_original_answer_files_read=True,Eye_reads=0,destination=str(dest.relative_to(ROOT))))
    print('PASS',len(rows),'full-size regenerated inputs; no original answers or Eye reads; no solver calls.',flush=True)
if __name__=='__main__':main()
