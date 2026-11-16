"""Optional TRAJPROP-root / frozen1330 SAT arm; no shared script edits."""
import sys
sys.dont_write_bytecode=True
import hashlib
import os
import subprocess
import time
from pathlib import Path
import tp1335_run as t
from em1330_model import Model as FrozenModel
CFG={}

class RootModel(FrozenModel):
    def __init__(self,packet,law,names=None,observe=True):
        super().__init__(packet,law,names,observe)
        data=t.read(t.ROOT/CFG['root_packet']);domains=data['root_domains'];n,a=self.n,self.a
        assert data['root_complete'] and data['root_consistent'] and len(domains)==(a+1)*n
        added=[]
        for x in range(1,a):
            for r in range(n):
                mask=domains[x*n+r]
                for v,lit in enumerate(self.T[x][r]):
                    if not mask & (1<<((v+1)%n)):added.append([-lit])
                if mask.bit_count()==1:
                    f=(mask&-mask).bit_length()-1;added.append([self.T[x][r][(f-1)%n]])
        for r in range(n):
            mask=domains[a*n+r]
            if self.Q is None:assert mask&(1<<names[r])
            else:
                for v,lit in enumerate(self.Q[r]):
                    if not mask&(1<<v):added.append([-lit])
        for clause in added:self.add(clause)
        self.root_unit_count=len(added)
        self.root_unit_sha256=hashlib.sha256(repr(added).encode()).hexdigest()
        if CFG.get('block_key'):
            key=t.read(t.ROOT/CFG['block_key']);used=t.observable_entries(packet,key)
            lits=[self.T[x][r][key['T'][x][r]] for x in range(1,a) for r in range(n) if used[x*n+r]]
            if self.Q is not None:lits += [self.Q[r][v] for r,v in enumerate(key['q']) if used[a*n+r]]
            self.add([-lit for lit in lits])
    def stats(self):
        return dict(super().stats(),trajectory_root_unit_clauses=self.root_unit_count,trajectory_root_unit_sha256=self.root_unit_sha256)

def planning(packet,law,engine):
    plan=t.estimate(packet,law,True);plan['estimated_peak_bytes']+=128*1024**2;plan['estimated_peak_GiB']=plan['estimated_peak_bytes']/1024**3
    plan['allowed']=plan['estimated_peak_bytes']<=12*1024**3;plan['root_unit_reserve_MiB']=128
    return plan

def setup(cfg=None):
    global CFG
    if cfg is not None:CFG=cfg
    t.Model=RootModel;t.__file__=str(Path(__file__).resolve());t.planning=planning

def tiny():
    tests=[]
    for tag,law,supplied in [('TINY_free_True','free',True),('TINY_free_False','free',False),('TINY_W3_True','W3',True),('TINY_W3_False','W3',False),('BLOCK_True','free',True),('BLOCK_False','free',False)]:
        packet=t.read(t.G/'inputs'/(tag+'.json'));raw=t.read(t.G/'outputs'/(tag+'.json'));n,a=packet['n'],packet['a']
        expected={tuple(flat) for flat in raw['solutions']};names=t.decode(raw['solutions'][0],n,a)['q'] if supplied else None
        setup(dict(root_packet=str((t.G/'outputs'/(tag+'.json')).relative_to(t.ROOT))))
        plan=planning(packet,law,'sat');assert plan['allowed'];t.event('HYBRID_TINY_MEMORY',tag=tag,planning=plan)
        m=RootModel(packet,law,names);got=set()
        while m.s.solve():
            key=m.decode_key();flat=tuple((v+1)%n for row in key['T'] for v in row)+tuple(key['q']);got.add(flat)
            assert all(t.cert(packet,key,law)[z] for z in ('legal','exact_encrypt','exact_decrypt'))
            m.add([-lit for lit in m.key_literals(key)])
        assert got==expected,(tag,len(got),len(expected))
        tests.append(dict(tag=tag,exact_key_set_agreement=True,solutions=len(got),root_unit_clauses=m.root_unit_count));m.close()
    t.write(t.R/'HYBRID_TINY.json',dict(pass_all=True,tests=tests))

def precheck():
    t.clock('hybrid_precheck_before',True);beg=time.monotonic();fd=(t.G/'tmp/HYBRID_TINY.log').open('w')
    c=subprocess.Popen([sys.executable,'-B',__file__,'tiny'],stdout=fd,stderr=subprocess.STDOUT,cwd=t.ROOT)
    t.event('CHILDREN',event='launch',tag='HYBRID_TINY',pid=c.pid,cap=180)
    try:c.wait(timeout=180)
    finally:
        if c.poll() is None:c.kill()
        c.wait();fd.close();t.event('CHILDREN',event='reap',tag='HYBRID_TINY',pid=c.pid,reaped=True,returncode=c.returncode,elapsed_seconds=time.monotonic()-beg)
    assert c.returncode==0,(t.G/'tmp/HYBRID_TINY.log').read_text()
    t.clock('hybrid_precheck_checkpoint')

def run():
    t.clock('hybrid_before');assert t.read(t.R/'STAGE1.json')['solved']<3
    configs=[];pins=[];checks=[]
    for p in t.plants():
        packet=t.read(t.ROOT/p['input']['path']);ans=t.read(t.ROOT/p['answer']['path']);n,a=packet['n'],packet['a'];tag=p['tag']
        rp=t.G/'outputs'/('V2_L26_traj_'+tag+'.json');root=t.read(rp);rc=t.read(t.G/'inputs'/('V2_L26_traj_'+tag+'_CONFIG.json'))
        assert rc['k']==26 and rc['packet']==p['input']['path'] and all(v==-1 for row in rc['moves'][1:] for v in row)
        assert rc['names']==ans['key']['q']
        flat=[(v+1)%n for row in ans['key']['T'] for v in row]+ans['key']['q']
        assert all(mask&(1<<v) for mask,v in zip(root['root_domains'],flat));pins.append(t.pin(rp));checks.append(dict(tag=tag,true_key_retained=True,entries_checked=len(flat)))
        configs.append(dict(tag='HYBRID_'+tag,engine='sat',packet=p['input']['path'],law=p['law'],names=ans['key']['q'],moves=[[-1]*n for _ in range(a)],root_packet=str(rp.relative_to(t.ROOT)),cap=1200,solver_version='trajectory-v2-root+SAT1330-v1'))
    t.write(t.R/'HYBRID_PROTOCOL.json',dict(utc=t.utc(),solver=t.pin(Path(__file__)),native=t.pin(t.ROOT/'scripts/tp1335_solver.cpp'),sat=t.pin(t.ROOT/'scripts/em1330_model.py'),controller=t.pin(t.ROOT/'scripts/tp1335_run.py'),root_pins=pins,root_true_key_checks=checks,cap_seconds=1200,workers=2,uniqueness_seconds=600,units='All excluded forward move edges and singleton positives from the names-supplied, k26 trajectory root; no guesses/probing or answer moves',choice='Optional frozen arm testing whether root-domain deductions assist SAT clause learning; same family and four development inputs.'))
    precheck();setup();records=t.batch(configs);unique=[]
    for cfg,r in zip(configs,sorted(records,key=lambda r:next(i for i,c in enumerate(configs) if c['tag']==r['tag']))):
        if r['status']=='SAT':unique.append(dict(cfg,tag='UNIQUE_'+cfg['tag'],cap=600,block_key=str((t.G/'outputs'/(cfg['tag']+'_KEY.json')).relative_to(t.ROOT))))
    uniqueness=t.batch(unique);solved=sum(r['status']=='SAT' for r in records)
    t.write(t.R/'HYBRID.json',dict(records=records,solved=solved,passes=solved>=3,uniqueness=uniqueness))
    t.clock('hybrid_checkpoint')

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='sat-child':setup(t.read(sys.argv[2]));t.sat_child(sys.argv[2])
    elif cmd=='tiny':tiny()
    else:run()
