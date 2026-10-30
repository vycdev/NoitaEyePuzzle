from common736 import *
def finalizer(z):
    statuses=z.get('eyes',[]);cells=read(G/'FROZEN_EYE_PROTOCOL.json')['catalogue']
    if z.get('control_failed'):v='FAILED_CONTROL'
    elif not z.get('pilot_pass',True):v='RELAXATION_WEAK'
    elif statuses.count('UNKNOWN')>len(cells)/2:v='UNKNOWN_CAP'
    elif statuses and all(x=='UNSAT' for x in statuses):v='ALL_ELIGIBLE_UNSAT'
    elif 'UNSAT' in statuses:v='PARTIAL_UNSAT'
    elif len(statuses)==len(cells) and all(x=='SAT' for x in statuses):v='ALL_SAT'
    else:v='UNKNOWN_CAP'
    return {'verdict':v,'excluded':[c for c,s in zip(cells,statuses) if s=='UNSAT'],'SAT':statuses.count('SAT'),'UNKNOWN':statuses.count('UNKNOWN'),'scoreboard_weight':0,'Eye_bits_removed':0}
def render(z):
    return '|Verdict|Excluded cells|SAT|UNKNOWN|\n|---|---|---:|---:|\n'+f"|{z['verdict']}|{', '.join(z['excluded']) or 'none'}|{z['SAT']}|{z['UNKNOWN']}|\n"
