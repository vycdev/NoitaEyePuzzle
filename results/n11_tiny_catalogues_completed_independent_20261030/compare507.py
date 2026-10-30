"""Frozen historical-schema comparator; isolated reference replay only AFTER seal.
No historical module is imported: extract inert function definitions by AST and
supply an owned, packet-only environment. No common/history/campaign executes.
"""
import ast,collections,datetime,functools,hashlib,itertools,json,math,os,random,re,subprocess,sys,time,types
from pathlib import Path
from fractions import Fraction as Q
from core507 import ROOT,compare,digest,dump,frozen_flat_likelihood,source_loader
HIST=Path('/Users/vycdev/code/NoitaEyePuzzle/results')
FROZEN=HIST/'ciphertext_only_n9_v4_20261030'
CONTROLS=HIST/'ciphertext_only_n11_v5_pruning_20261030/controls463.py'

def defs(path,names,namespace):
    text=path.read_text();tree=ast.parse(text);nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and ((names is None and n.name!='main') or names is not None and n.name in names)]
    if names is not None:assert {n.name for n in nodes}==set(names),(path,names,[n.name for n in nodes])
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),namespace)

def environment(dest):
    from packets507 import load_factory
    dest.mkdir(parents=True,exist_ok=True);(dest/'generated').mkdir(exist_ok=True)
    factory=load_factory(dest);probability=source_loader(dest)
    history=types.SimpleNamespace(old=factory)
    # This method belongs to the owned namespace, not to historical common.
    c=types.SimpleNamespace(ROOT=dest,REPO=HIST.parent,FROZEN=FROZEN,history=lambda:history,digest=digest,save=lambda name,v:dump(dest/name,v))
    ns=dict(c=c,collections=collections,itertools=itertools,json=json,math=math,subprocess=subprocess,time=time,Q=Q,Path=Path,os=os,sys=sys,random=random,functools=functools,re=re,probability=probability,C=Q(7836693,500000000),old=factory)
    defs(FROZEN/'controls349.py',None,ns)
    defs(FROZEN/'solver270.py',['parse_witness','legal','physical','aligned_distance'],ns)
    defs(FROZEN/'solver_single349.py',['ball_center'],ns)
    defs(CONTROLS,None,ns)
    # HARNESS is a literal constant; no module top-level code/import is executed.
    tree=ast.parse(CONTROLS.read_text());harness=None
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='HARNESS' for t in node.targets):harness=ast.literal_eval(node.value)
    assert isinstance(harness,str)
    source=(FROZEN/'search349.cpp').read_text().split('int main(')[0]+harness.replace('READ_SOURCE','').replace(' EXTRA_STATS','')
    cpp=dest/'generated/tiny_v4.cpp';cpp.write_text(source)
    subprocess.run(['clang++','-std=c++17','-O3','-DCONTROL_EXACT',str(cpp),'-o',str(cpp.with_suffix(''))],check=True)
    paths=[CONTROLS,FROZEN/'controls349.py',FROZEN/'solver270.py',FROZEN/'solver_single349.py',FROZEN/'search349.cpp']
    dump(dest/'ISOLATED_SOURCES.json',dict(files=[dict(path=str(p),sha256=digest(p),bytes=p.stat().st_size) for p in paths],imports_executed='Only stdlib and pinned factory/likelihood plus owned source_bounds adapter; AST-selected historical function definitions are inert until evaluate. No common/history/campaign module.'))
    return ns

def perform(census,dest,rebuild=False):
    from run507 import check_seal,check_freeze,clock
    check_seal();check_freeze();clock('comparison_before' if not rebuild else 'comparison_rebuild_before')
    dest.mkdir(parents=True,exist_ok=True)
    # First historical result reads happen here, after all independent objects seal.
    receipts={}
    for version,rel in [('476','ciphertext_only_n11_constraint_discovery_20261030'),('463','ciphertext_only_n11_v5_pruning_20261030')]:
        p=HIST/rel/'TINY_CONTROLS.json';v=json.loads(p.read_text());receipts[version]=v
        dump(dest/f'PRODUCER_{version}.json',v)
    env=environment(dest/'reference');rows=[]
    for tag in range(463000000,463000012):
        clock(f'compare_{tag}_before');packet=json.loads((census/f'case{tag}.packet.json').read_text());cat=json.loads((census/f'case{tag}.catalogue.json').read_text())
        native=env['native_input'](packet,dest/'reference/generated'/f'tiny{tag}.native')
        ref,stats=env['evaluate'](packet,native,'v4')
        # Production-shaped tuple-key dictionaries enter the SAME frozen comparator
        # that already consumed serialized deterministic fixtures before the pilot.
        outcome=compare(cat,ref)
        from core507 import transport_ref
        dump(dest/f'REFERENCE_{tag}.json',transport_ref(ref))
        row=dict(tag=tag,comparison=outcome,physical_classes=cat['physical_classes'],positive_classes=cat['positive_classes'],primary_centres=cat['primary_centres'])
        rows.append(row);dump(dest/f'REFERENCE_STATS_{tag}.json',stats)
        print(json.dumps(dict(tag=tag,comparison_match=outcome['match'])),flush=True)
        clock(f'compare_{tag}_checkpoint',True)
    scientific=dict(rows=rows,matching_cases=sum(r['comparison']['match'] for r in rows))
    result=dict(status='MATCH' if scientific['matching_cases']==12 else 'DISAGREEMENT',scientific=scientific,comparison_scope='Full physical classes/masses, positive weights, Fraction posteriors, all primary centres and selected primary centre; producer isolated tiny reference path. Original476/463 reported receipts retained after seal.',shared='Pinned source likelihood and synthetic factory; isolated producer tiny path is used only as the post-seal comparison object. Independent physical/key-prior census and named-key oracle remain separate.')
    dump(dest/'COMPARISON.json',result)
    if not rebuild:dump(ROOT/'COMPARISON.json',result)
    clock('comparison_checkpoint' if not rebuild else 'comparison_rebuild_checkpoint',True);return result

if __name__=='__main__':print(json.dumps(perform(ROOT/'generated/census',ROOT/'generated/comparison'),indent=2))
