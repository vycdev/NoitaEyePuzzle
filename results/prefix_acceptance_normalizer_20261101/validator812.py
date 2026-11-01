"""Separate reverse-lineage witness validator, exact rational mass, report checks.

Does not import observer or constraint member. Pre-noise values are reconstructed
directly from base and the last applicable fork, not a replayed mutable array.
"""
from fractions import Fraction
from math import factorial
from schema812 import validate,PAIRS,output_valid,fraction_text

def before_noise(p,h,i,t):
    for f,vs in reversed(list(zip(p['forks'],h['forks']))):
        if f['at']==t:
            for ch,v in zip(f['children'],vs):
                if i in ch:return v
    return h['base'][t]

def reverse_output(p,h):
    m=next(m for m in p['motifs'] if m['size']==h['motif_size'])
    copies=[]
    for g,s in zip(m['groups'],h['starts']):copies.extend([(g['body'],s),(g['body'],s+g['offset'])])
    nd={tuple(site):e for site,e in zip(p['noise_sites'],h['noise'])}
    rows=[]
    for i,n in enumerate(p['lengths']):
        row=[]
        for t in range(n):
            found=False
            for f,e in reversed(list(zip(p['forks'],h['edits']))):
                at=f['at']+1
                if i in f['children'][e['child']] and at<=t<at+p['block_length']:
                    row.append(e['word'][t-at]);found=True;break
            if found:continue
            for c in reversed(p['copy_order']):
                body,at=copies[c]
                if body==i and at<=t<at+m['size']:
                    row.append(h['motif_word'][t-at]);found=True;break
            if found:continue
            ev=nd.get((i,t))
            row.append(ev['value'] if ev and ev['on'] else before_noise(p,h,i,t))
        rows.append(row)
    return rows

def lcp_accept(p,x):
    if not output_valid(p,x):return False
    for (i,j),t in zip(PAIRS,p['prefix']):
        for k in range(t):
            if x[i][k]!=x[j][k]:return False
        if t<min(len(x[i]),len(x[j])) and x[i][t]==x[j][t]:return False
    return True

def check(p,h,x=None,require_accept=True):
    validate(p);a=p['alphabet'];errors=[];mass=Fraction(1,a**max(p['lengths']))
    symbol=lambda v:type(v) is int and 0<=v<a
    if len(h.get('base',[]))!=max(p['lengths']) or not all(map(symbol,h.get('base',[]))):
        return {'ok':False,'errors':['base_completion'],'mass':None}
    if len(h.get('forks',[]))!=len(p['forks']):return {'ok':False,'errors':['fork_completion'],'mass':None}
    for f,vs in zip(p['forks'],h['forks']):
        if len(vs)!=len(f['children']) or not all(map(symbol,vs)) or len(set(vs))!=len(vs):errors.append('fork_injection')
        mass/=factorial(a)//factorial(a-len(f['children']))
    if len(h.get('noise',[]))!=len(p['noise_sites']):return {'ok':False,'errors':['noise_completion'],'mass':None}
    prob=Fraction(*p['noise_probability'])
    for (i,t),e in zip(p['noise_sites'],h['noise']):
        if type(e.get('on')) is not bool:errors.append('noise_switch');continue
        if e['on']:
            if not symbol(e['value']) or e['value']==before_noise(p,h,i,t):errors.append('noise_replacement')
            mass*=prob/(a-1)
        else:
            if e['value'] is not None:errors.append('noise_unused_value')
            mass*=1-prob
    ms=[m for m in p['motifs'] if m['size']==h.get('motif_size')]
    if len(ms)!=1:return {'ok':False,'errors':errors+['motif_size'],'mass':None}
    m=ms[0];mass/=len(p['motifs'])*len(m['words'])
    if h['motif_word'] not in m['words']:errors.append('motif_word')
    if len(h.get('starts',[]))!=2:return {'ok':False,'errors':errors+['start_completion'],'mass':None}
    for g,s in zip(m['groups'],h['starts']):
        if s not in g['starts']:errors.append('copy_start')
        mass/=len(g['starts'])
    if len(h.get('edits',[]))!=len(p['edits']):return {'ok':False,'errors':errors+['edit_completion'],'mass':None}
    for e,sup in zip(h['edits'],p['edits']):
        if e['child'] not in sup['children']:errors.append('edit_child')
        if e['word'] not in sup['words']:errors.append('edit_word')
        mass/=len(sup['children'])*len(sup['words'])
    # Invalid discrete choices must not be used as indices in a later check.
    if errors:return {'ok':False,'errors':errors,'mass':None}
    actual=reverse_output(p,h)
    if x is not None and actual!=x:errors.append('last_writer_output')
    if require_accept and not lcp_accept(p,actual):errors.append('acceptance')
    return {'ok':not errors,'errors':errors,'mass':fraction_text(mass) if not errors else None,'output':actual}

def zero_normalizer(p):
    """Narrow constructive contradiction certificate for the B-zero variant."""
    validate(p)
    if len(p['forks'])!=2 or p['edits'][0]['children']!=[0]:return None
    f=p['forks'][0];g=p['forks'][1]
    if f['at']!=0 or g['at']!=1 or p['block_length']<1:return None
    if not (0 in f['children'][0] and 1 in f['children'][0]):return None
    ix=PAIRS.index((0,1))
    if p['prefix'][ix]!=1:return None
    if any(0 in ff['children'][ch] or 1 in ff['children'][ch] for ff,e in zip(p['forks'][1:],p['edits'][1:]) for ch in e['children'] if ff['at']+1<=1):return None
    return {'type':'forced_pair_equal_after_root_edit','pair':[0,1],'coordinate':1,'required_lcp':1}

def validate_decision(row):
    assert row['decision'] in ('MEMBER','ZERO','UNKNOWN','INVALID')
    if row['decision']=='MEMBER':assert row.get('witness_valid') and Fraction(row['mass'])>0
    if row['decision']=='ZERO':assert row.get('zero_reason') in ('exact_lcp','output_domain','existential_unsat','exhaustive_absence','normalizer_zero')
    if row.get('capped') or row.get('missing'):assert row['decision']=='UNKNOWN'
    assert row['normalizer'] in ('POSITIVE','ZERO','UNKNOWN','INVALID')
    if row['normalizer']=='ZERO':assert row.get('normalizer_certificate')
    if row['normalizer']=='ZERO':assert row['decision']!='MEMBER'
    if row['normalizer']=='POSITIVE':assert Fraction(row['normalizer_witness_mass'])>0
    assert row['historical_provenance']=='UNVERIFIED'
    return True
