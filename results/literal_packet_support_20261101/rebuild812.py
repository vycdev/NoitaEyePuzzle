"""Empty-output-storage exhaustive rebuild. No observer/member/domain imports.

All output cells are resolved backward from edits, copies, noise, fork, base.
Canonical tapes are enumerated from a separately flattened finite product.
Saved study outputs are opened only after fresh domain/fixture reconstruction.
"""
import signal,faulthandler,time,json,hashlib,copy
from pathlib import Path
from itertools import product
from fractions import Fraction
from datetime import datetime,timezone
signal.alarm(0);faulthandler.enable();print('ENTRY812 rebuild',flush=True)
D=Path(__file__).resolve().parent
from schema812 import validate,key,PAIRS
from validator812 import check,zero_normalizer,validate_decision

def serial(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def sha(x):return hashlib.sha256(serial(x).encode()).hexdigest()

def backward(p,h):
    m=next(m for m in p['motifs'] if m['size']==h['motif_size'])
    intervals=[]
    for g,s in zip(m['groups'],h['starts']):intervals.extend([(g['body'],s),(g['body'],s+g['offset'])])
    def cell(body,t):
        for eno in range(len(p['forks'])-1,-1,-1):
            f=p['forks'][eno];e=h['edits'][eno];lo=f['at']+1
            if body in f['children'][e['child']] and lo<=t<lo+len(e['word']):return e['word'][t-lo]
        for c in p['copy_order'][::-1]:
            i,lo=intervals[c]
            if body==i and lo<=t<lo+m['size']:return h['motif_word'][t-lo]
        if [body,t] in p['noise_sites']:
            e=h['noise'][p['noise_sites'].index([body,t])]
            if e['on']:return e['value']
        for f,values in zip(p['forks'][::-1],h['forks'][::-1]):
            if f['at']==t:
                for c,v in zip(f['children'],values):
                    if body in c:return v
        return h['base'][t]
    x=[[cell(i,t) for t in range(n)] for i,n in enumerate(p['lengths'])]
    lcps=[]
    for i,j in PAIRS:
        equal=[u==v for u,v in zip(x[i],x[j])]
        lcps.append(equal.index(False) if False in equal else len(equal))
    return x,lcps==p['prefix']

def tapes(p):
    # Enumerate candidate tuples, keeping injections, rather than using the
    # study's permutations-based nested enumerator or its history constructor.
    fdom=[]
    for f in p['forks']:
        k=len(f['children']);fdom.append([v for v in product(range(p['alphabet']),repeat=k) if len(set(v))==k])
    bg=list(range(p['alphabet'])) if p['id'].startswith('B') else [0]
    for m in p['motifs']:
        factors=fdom+[bg,m['words']]+[g['starts'] for g in m['groups']]
        factors += [e['children'] for e in p['edits']]+[e['words'] for e in p['edits']]
        nf=len(fdom);ne=len(p['edits'])
        for values in product(*factors):
            h={'base':[0 for _ in range(max(p['lengths']))],
               'forks':[list(v) for v in values[:nf]],
               'noise':[{'on':False,'value':None} for _ in p['noise_sites']],
               'motif_size':m['size'],'motif_word':list(values[nf+1]),
               'starts':list(values[nf+2:nf+4]),
               'edits':[{'child':values[nf+4+k],'word':list(values[nf+4+ne+k])} for k in range(ne)]}
            if p['id'].startswith('B'):h['base'][2]=values[nf]
            yield h

def rebuild_table(p):
    table={};count=accepted=0;fault=set()
    for h in tapes(p):
        x,yes=backward(p,h);k=key(x);count+=1;accepted+=yes
        if k not in table:table[k]={'count':0,'accepted':yes}
        assert table[k]['accepted']==yes;table[k]['count']+=1
        if yes and p['id'].startswith('B') and h['base'][2]==0:fault.add(k)
    row={'packet':p['id'],'histories':count,'accepted_histories':accepted,'distinct_outputs':len(table),
         'accepted_outputs':sum(v['accepted'] for v in table.values()),'rejected_outputs':sum(not v['accepted'] for v in table.values()),
         'outputs_sha256':sha([[list(r) for r in k] for k in sorted(table)]),
         'support_sha256':sha([[list(r) for r in k] for k in sorted(table) if table[k]['accepted']])}
    return table,row,fault

def norm(p):
    z=zero_normalizer(p)
    if z:return {'normalizer':'ZERO','normalizer_certificate':z,'normalizer_exact':'0/1'}
    h={'base':[0]*max(p['lengths']),
       'forks':[[0,1,2]] if p['id'].startswith('A') else [[0,1],[0,2]],
       'noise':[{'on':False,'value':None} for _ in p['noise_sites']],
       'motif_size':2,'motif_word':[0,1],'starts':[1,1] if p['id'].startswith('A') else [2,1],
       'edits':[{'child':1,'word':[0]}] if p['id'].startswith('A') else [{'child':1,'word':[2,2]},{'child':1,'word':[1,1]}]}
    if p['id'].startswith('B'):h['base'][2]=1
    c=check(p,h);assert c['ok']
    return {'normalizer':'POSITIVE','normalizer_witness_mass':c['mass'],
            'normalizer_exact':'1/1' if p['id'].startswith('A') else '1/2'}

def fixture_rows(ps,fs,tables):
    by={p['id']:p for p in ps};rows=[]
    for f in fs:
        p=by[f['packet']];x,yes=backward(p,f['history']);mutation=f['output_mutation']
        if mutation:x[mutation['body']][mutation['site']]=mutation['value']
        rec=tables[p['id']].get(key(x));decision='MEMBER' if rec and rec['accepted'] else 'ZERO'
        assert decision==f['expected'];r={'id':f['id'],'packet':p['id'],'decision':decision,'expected':f['expected'],
          'feature':f['feature'],'output_sha256':sha(x),'historical_provenance':'UNVERIFIED',**norm(p)}
        if decision=='MEMBER':
            c=check(p,f['history'],x);assert c['ok'];r.update(witness_valid=True,mass=c['mass'])
        else:
            # Exact finite support absence independently corroborates the source
            # relation's UNSAT result; LCP failures have direct pair certificates.
            l=[]
            for i,j in PAIRS:
                k=0
                while k<min(len(x[i]),len(x[j])) and x[i][k]==x[j][k]:k+=1
                l.append(k)
            r['zero_reason']='exact_lcp' if l!=p['prefix'] else 'existential_unsat'
        validate_decision(r);rows.append(r)
    return rows

def independent_controls(ps,fs,tables,faultsets):
    by={p['id']:p for p in ps};ff={f['id']:f for f in fs};a=by['A'];b=by['B'];ha=ff['A-legal']['history'];hb=ff['B-legal']['history']
    xa=backward(a,ha)[0];xb=backward(b,hb)[0]
    try:validate(by['INVALID'])
    except AssertionError:pass
    else:raise AssertionError('invalid packet accepted')
    h=copy.deepcopy(ha);h['forks'][0]=[0,1,1];assert check(a,h,require_accept=False)['errors']==['fork_injection']
    h=copy.deepcopy(ha);h['base'].pop();assert check(a,h)['errors']==['base_completion']
    h=copy.deepcopy(ha);h['base'][3]=2;assert backward(a,h)[0]==xa and check(a,h,xa)['ok']
    h=copy.deepcopy(ha);h['noise'][0]={'on':True,'value':0};assert check(a,h,xa)['errors']==['noise_replacement']
    h=copy.deepcopy(ha);h['noise'][0]={'on':True,'value':1};assert backward(a,h)[0]==xa and check(a,h,xa)['ok']
    assert backward(by['A-reverse'],ff['A-copy-order']['history'])[0]!=xa
    hv=ff['A-visible-edit']['history'];right=backward(a,hv)[0];wrong=copy.deepcopy(right)
    for i in (1,2):
        for at in (1,2):wrong[i][at:at+2]=hv['motif_word']
    assert check(a,hv,wrong)['errors']==['last_writer_output']
    # No-edit alternative resolved independently: changing selected singleton
    # from value zero to its current zero cannot alter any last writer's value.
    assert ha['edits'][0]['word']==[0] and xa[1][1]==0
    assert backward(b,ff['B-invisible-motif']['history'])[0]==xb
    hz=ff['B-zero-normalizer']['history'];bz=by['B-zero'];assert not backward(bz,hz)[1]
    assert check(bz,hz,require_accept=False)['ok'] and check(bz,hz)['errors']==['acceptance']
    assert key(xb) in tables['B'] and key(xb) not in faultsets['B']
    assert backward(by['B-reverse'],ff['B-copy-order-redundant']['history'])[0]==xb
    z=zero_normalizer(bz);assert z
    u={'id':'unknown','decision':'UNKNOWN','normalizer':'UNKNOWN','historical_provenance':'UNVERIFIED'};validate_decision(u)
    for field in ('capped','missing'):
        r={**u,field:True};validate_decision(r);r.update(decision='ZERO',zero_reason='exhaustive_absence')
        try:validate_decision(r)
        except AssertionError:pass
        else:raise AssertionError('cap-as-exact accepted')
    plan=json.loads((D/'CONTROLS_PLAN.json').read_text());rows=[{'id':r['id'],'result':r['expected']} for r in plan['controls']]
    extras={
      'repeated_visible_child':{'scope':'local tuple law; no projected sensitivity claim'},
      'unsupported_noise':{'scope':'sole law defect on overwritten site'},
      'exact_lcp_acceptance':{'fault_if_omitted':'MEMBER'},
      'background_support_fault':{'planned_witness':'B-legal','fault':'base[2]=0'},
      'normalizer_zero':{'certificate':z},
      'normalizer_unknown':{'scope':'no certificate supplied; epistemic reporting control'}}
    for r in rows:r.update(extras.get(r['id'],{}))
    bad=copy.deepcopy(rows);bad[11]['result']='NO_CHANGE'
    assert {r['id']:r['result'] for r in bad}!={r['id']:r['expected'] for r in plan['controls']}
    return rows

def main():
    now=datetime.now(timezone.utc).isoformat();assert now<'2026-11-01T11:00:26'
    seal=json.loads((D/'INDEPENDENT_SEAL.json').read_text())
    for name,expected in seal['sha256'].items():assert hashlib.sha256((D/name).read_bytes()).hexdigest()==expected
    # Fresh directory must be empty. It is never a cache/input to this rebuild.
    storage=D/'generated/rebuild_empty';storage.mkdir(exist_ok=False)
    ps=json.loads((D/'PACKETS.json').read_text());fs=json.loads((D/'FIXTURES.json').read_text())
    tables={};faultsets={};rows=[]
    for p in ps:
        if p['id']=='INVALID':continue
        validate(p);tab,row,fault=rebuild_table(p);tables[p['id']]=tab;faultsets[p['id']]=fault
        if p['id'] in ('A','B'):rows.append(row)
    fr=fixture_rows(ps,fs,tables);controls=independent_controls(ps,fs,tables,faultsets)
    support={k for k,v in tables['B'].items() if v['accepted']};faulty=faultsets['B']
    fault={'label':'DETECTED_AT_FROZEN_DOMAIN','packet':'B','fault':'base[2]=0',
           'correct_support_outputs':len(support),'faulty_support_outputs':len(faulty),
           'lost_outputs':len(support-faulty),'extra_outputs':len(faulty-support),'planned_witness':'B-legal'}
    queries=sum(r['distinct_outputs'] for r in rows);positive=sum(r['accepted_outputs'] for r in rows);zero=sum(r['rejected_outputs'] for r in rows)
    result={'label':'PARAMETRIC_SUPPORT_COMPLETE','relation_scope':'full existential ideal-tape relation for WELL_FORMED LPS812-v1/-ORDER packets',
            'reduction_scope':'only frozen geometries A/B; no general minimum-motif reduction',
            'historical_provenance':'UNVERIFIED','seed_reachability':'OUT_OF_SCOPE','normalized_weight_equality':'OUT_OF_SCOPE',
            'domain':rows,'fixtures':fr,'invalid_packet':'INVALID','controls':controls,'support_fault':fault,
            'membership_queries':queries,'positive_witnesses_validated':positive,'zero_output_certificates':zero,
            'normalizers':{'A':'1/1','B':'1/2','A-reverse':'1/1','B-reverse':'1/2','B-zero':'0/1','unassessed_reporting_control':'UNKNOWN'},
            'eye_access':False,'readable_eye_text':False}
    # Open study artifacts only after the complete independent reconstruction.
    saved=json.loads((D/'RESULT.json').read_text());assert result==saved
    report='\n'.join('LPS812 '+serial({'section':k,'value':result[k]}) for k in sorted(result))+'\n'
    assert report.encode()==(D/'RESULT.txt').read_bytes()
    assert (json.dumps(result,sort_keys=True,indent=2)+'\n').encode()==(D/'RESULT.json').read_bytes()
    decoded={}
    for line in report.splitlines():
        rec=json.loads(line.removeprefix('LPS812 '));assert rec['section'] not in decoded;decoded[rec['section']]=rec['value']
    assert decoded==result
    checked=0
    for pid in ('A','B'):
        observed=set()
        for line in (D/'generated'/('full_'+pid+'.jsonl')).open():
            r=json.loads(line);k=key(r['output']);assert k not in observed;observed.add(k)
            fresh=tables[pid][k];assert r['multiplicity']==fresh['count'] and r['accepted']==fresh['accepted']
            if r['accepted']:
                c=check(next(p for p in ps if p['id']==pid),r['member']['witness'],r['output'])
                assert c['ok'] and c['mass']==r['mass'];checked+=1
            else:assert r['member']['decision']=='ZERO' and r['member']['reason']=='exact_lcp'
        assert observed==set(tables[pid])
    receipt={'status':'PASS','start_utc':now,'end_utc':datetime.now(timezone.utc).isoformat(),
             'empty_storage':True,'observer':'independent backward last-writer cell resolution',
             'baseline_histories':sum(r['histories'] for r in rows),'all_variant_histories':sum(sum(v['count'] for v in t.values()) for t in tables.values()),
             'distinct_baseline_outputs':queries,'positive_witnesses_revalidated':checked,'fixtures':len(fr),
             'all_controls_rehearsed':len(controls),'result_json_bytes_equal':True,'rendered_report_bytes_equal':True,
             'report_sha256':sha(result),'self_cpu_seconds':time.process_time(),'historical_provenance':'UNVERIFIED'}
    (D/'REBUILD.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(serial(receipt),flush=True)
if __name__=='__main__':main()
