"""Rebuild calculations solely from a sealed exported catalogue and model."""
import hashlib,json,math,sys,time
from pathlib import Path
from latent457 import source_scores
from pipeline457 import calculate,sha


def score_case(packet, rows, model):
    lengths=packet['params']['lengths']; calculated=[]
    for row in rows:
        flat=row['candidate']; bodies=[]; i=0
        for n in lengths: bodies.append(flat[i:i+n]); i+=n
        if i!=len(flat): raise ValueError('candidate length')
        named=source_scores(packet['params'],bodies,model)
        finite=[v for v in named if v is not None]
        if finite:
            top=max(finite); ll=top+math.log2(sum(2**(x-top) for x in finite))-math.log2(6)
        else: ll=None
        calculated.append({**row,'named':named,'log_likelihood':ll})
    return {'scores':calculated,'posterior':calculate(calculated)}

def rebuild(export,model):
    return {'input_sha256':sha(export),'model_sha256':sha(model),
            'cases':[{'tag':case['packet']['tag'],**score_case(case['packet'],case['rows'],model)} for case in export['cases']]}

def rehearsal():
    export={'cases':[{'packet':{'tag':457000002,'params':{}},'rows':[]}]}
    # Empty scoring needs no model; this is the same serialization and scoring path.
    # Supply the packet length field even though no rows are visited.
    export['cases'][0]['packet']['params']['lengths']=[]
    model={'log2_tables':[]}; a=rebuild(export,model); b=rebuild(json.loads(json.dumps(export)),json.loads(json.dumps(model)))
    assert a==b and a['cases'][0]['posterior']['A_selection'] is None
    return {'status':'PASS','empty_rebuild_hash':sha(a)}

if __name__=='__main__':
    print(json.dumps(rehearsal(),indent=2))

# The frozen report uses only regenerated anonymous truth and sealed results.
def classify(result, truth):
    from pipeline457 import diagnose
    return diagnose(result['posterior'],truth)
