"""Owned literal recipes. No historical params; no source membership outcomes."""
from itertools import product
import json,copy
from pathlib import Path
from schema812 import validate,PAIRS
D=Path(__file__).resolve().parent

def packets():
    terminal=[0,3,4,5,6,7,8];allb=list(range(9))
    pa=[1 if i in terminal and j in terminal else 0 for i,j in PAIRS]
    pb=[0 if 2 in (i,j) else (1 if 1 in (i,j) else 3) for i,j in PAIRS]
    words2=[list(w) for w in product(range(3),repeat=2)]
    a={'id':'A','version':'LPS812-v1','alphabet':3,'lengths':[1,4,4,1,1,1,1,1,1],
       'prefix':pa,'forks':[{'at':0,'group':allb,'children':[terminal,[1],[2]]}],
       'noise_probability':[3,25],'noise_sites':[[1,1],[1,2],[1,3],[2,1],[2,2],[2,3]],
       'motifs':[{'size':2,'words':words2,'groups':[{'body':1,'starts':[1],'offset':1},{'body':2,'starts':[1],'offset':1}]}],
       'copy_order':[0,1,2,3],'block_length':1,
       'edits':[{'children':[1,2],'words':[[0],[1],[2]]}]}
    big=[0,1,3,4,5,6,7,8]
    b={'id':'B','version':'LPS812-v1','alphabet':3,'lengths':[3,5,4,3,3,3,3,3,3],
       'prefix':pb,'forks':[{'at':0,'group':allb,'children':[big,[2]]},{'at':1,'group':big,'children':[terminal,[1]]}],
       'noise_probability':[3,25],'noise_sites':[[1,2],[1,3],[1,4],[2,1],[2,2],[2,3]],
       'motifs':[{'size':2,'words':words2,'groups':[{'body':1,'starts':[2],'offset':1},{'body':2,'starts':[1],'offset':1}]}],
       'copy_order':[0,1,2,3],'block_length':2,
       'edits':[{'children':[0,1],'words':[[0,0],[1,1],[2,2]]},{'children':[1],'words':[[0,0],[1,1],[2,2]]}]}
    ar=copy.deepcopy(a);ar.update(id='A-reverse',version='LPS812-v1-ORDER',copy_order=[1,0,3,2])
    br=copy.deepcopy(b);br.update(id='B-reverse',version='LPS812-v1-ORDER',copy_order=[1,0,3,2])
    bz=copy.deepcopy(b);bz['id']='B-zero';bz['edits'][0]['children']=[0]
    bad=copy.deepcopy(a);bad['id']='INVALID';bad['forks'][0]['children']=[[0,3,4,5,6,7,8],[1],[1,2]]
    return [a,b,ar,br,bz,bad]

def history(p):
    return {'base':[0]*max(p['lengths']),
            'forks':[[0,1,2]] if p['id'].startswith('A') else [[0,1],[0,2]],
            'noise':[{'on':False,'value':None} for _ in p['noise_sites']],
            'motif_size':2,'motif_word':[0,1],
            'starts':[1,1] if p['id'].startswith('A') else [2,1],
            'edits':[{'child':1,'word':[0]}] if p['id'].startswith('A') else [{'child':1,'word':[2,2]},{'child':1,'word':[1,1]}]}

def fixtures(ps):
    by={p['id']:p for p in ps};out=[]
    def add(name,pid,expect='MEMBER',changes=None,mutate=None,feature=''):
        h=history(by[pid])
        if pid.startswith('B'):h['base'][2]=1
        for path,value in changes or []:
            at=h
            for k in path[:-1]:at=at[k]
            at[path[-1]]=value
        out.append({'id':name,'packet':pid,'history':h,'output_mutation':mutate,
                    'expected':expect,'feature':feature})
    add('A-legal','A',feature='accepted companion')
    add('A-visible-edit','A',changes=[(['edits',0,'word'],[2])],feature='visible edit')
    add('A-invisible-edit','A',feature='edit writes existing value; removing it changes nothing')
    add('A-copy-order','A-reverse',feature='overlapping copy order differs visibly from A-legal')
    add('A-fork-permutation','A',changes=[(['forks',0],[1,0,2])],feature='distinct legal fork injection')
    add('A-lcp-zero','A',expect='ZERO',mutate={'kind':'set','body':2,'site':0,'value':1},feature='exact LCP 0 fails')
    add('B-legal','B',feature='retained nonzero background; positive normalizer')
    add('B-invisible-motif','B',changes=[(['motif_word'],[2,1])],feature='first motif token is overwritten everywhere')
    add('B-copy-order-redundant','B-reverse',feature='later edits erase copy-order difference')
    add('B-zero-normalizer','B-zero',expect='ZERO',changes=[(['edits',0,'child'],0)],feature='root edit destroys nested split')
    add('B-fork-permutation','B',changes=[(['forks',1],[2,0]),(['base',2],2)],feature='different legal nested fork and background')
    add('B-copy-consistency-zero','B',expect='ZERO',mutate={'kind':'set','body':1,'site':4,'value':2},feature='LCPs valid but shared surviving motif token conflicts')
    return out

if __name__=='__main__':
    import signal,faulthandler
    signal.alarm(0);faulthandler.enable();print('ENTRY812 recipes',flush=True)
    ps=packets()
    for p in ps[:-1]:validate(p)
    try:validate(ps[-1])
    except AssertionError:pass
    else:raise AssertionError('invalid recipe accepted')
    (D/'PACKETS.json').write_text(json.dumps(ps,indent=2)+'\n')
    (D/'FIXTURES.json').write_text(json.dumps(fixtures(ps),indent=2)+'\n')
    (D/'DOMAIN.json').write_text(json.dumps({'baseline_packets':['A','B'],
      'A':{'base_coordinates_retained':[],'history_count':324,'factors':[6,9,2,3]},
      'B':{'base_coordinates_retained':[2],'history_count':17496,'factors':[6,6,3,9,2,3,3]},
      'total_histories':17820,'maximum_histories':100000,'pilot_unique_queries_per_packet':64,
      'passes':2,'forecast_factor':2,'delivery_cpu_reserve':20,'limit_cpu_seconds':600},indent=2)+'\n')
    print('Authored two baseline geometries, three lawful variants, one invalid packet, twelve recipes; no membership run.',flush=True)
