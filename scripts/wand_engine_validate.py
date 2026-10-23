"""Differential controls against unmodified local gun.lua in standalone Lua 5.1.

No game process or native game library is loaded. C++ effect callbacks are stubs;
the public coordinate RNG port supplies one identical random tape to both sides.
"""
from __future__ import annotations
from copy import deepcopy
import hashlib, json, random, sys
from pathlib import Path
from wand_engine import Card,Wand
from noita_native_rng import NativeRng,seed_state,step
from wand_deck_audit import ROOT,OUT,GEN,write_json,sha
sys.path.insert(0,str(GEN/'deps'))
from lupa.lua51 import LuaRuntime

DRAWS={'HORIZONTAL_ARC':1,'BLOOD_MAGIC':1,'BURST_2':2,'BURST_3':3,'BURST_4':4,'BURST_8':8}
DRAWS.update({s:1 for s in ['LIGHT_BULLET_TRIGGER','LIGHT_BULLET_TIMER','BULLET_TRIGGER','BULLET_TIMER','SLOW_BULLET_TRIGGER','SLOW_BULLET_TIMER','HEAVY_BULLET_TRIGGER','HEAVY_BULLET_TIMER','SPITTER_TIMER','SPITTER_TIER_2_TIMER','SPITTER_TIER_3_TIMER','BUBBLESHOT_TRIGGER','BOUNCY_ORB_TIMER']})
DRAWS.update(LIGHT_BULLET_TRIGGER_2=2,BLACK_HOLE_DEATH_TRIGGER=1)
SUPPORTED=['LIGHT_BULLET','FREEZING_GAZE','X_RAY','HORIZONTAL_ARC','BLOOD_MAGIC','BURST_2','BURST_3','BURST_4','BURST_8']

class Oracle:
 def __init__(self,label,cards,shuffle,ws,reduce_uses=True):
  self.lua=LuaRuntime(unpack_returned_tuples=True);g=self.lua.globals();self.g=g
  self.loaded=set();self.label=label;self.ws=ws;self.frame=0;self.events=[];self.rng_log=[]
  def load(name):
   if name in self.loaded:return
   self.loaded.add(name)
   if name in ('data/scripts/gun/gun_enums.lua','data/scripts/gun/gunaction_generated.lua','data/scripts/gun/gun_generated.lua','data/scripts/gun/gunshoteffects_generated.lua'):
    self.lua.execute((GEN/label/name).read_text(encoding='utf8'))
  g.dofile_once=load;g.dofile=load
  for n in ('OnActionPlayed','OnNotEnoughManaForAction','ActionUsed','LogAction','RegisterGunAction','RegisterGunShotEffects','RegisterGun','SetProjectileConfigs','BeginProjectile','EndProjectile','BeginTriggerTimer','BeginTriggerHitWorld','BeginTriggerDeath','EndTrigger','StartReload'):
   g[n]=lambda *args:None
  g.ActionUsesRemainingChanged=lambda *args:reduce_uses
  g.EntityGetWithTag=lambda *args:self.lua.table()
  g.GetUpdatedEntityID=lambda:0
  g.EntityGetComponent=lambda *args:None
  g.EntityGetComponentIncludingDisabled=lambda *args:None
  g.EntityInflictDamage=lambda *args:None
  g.GameGetFrameNum=lambda:self.frame
  def setseed(x,y): self.rng=NativeRng(self.ws,int(x),int(y))
  def draw(lo,hi):
   r=self.rng.draw(int(lo),int(hi));self.rng_log.append([self.frame,int(hi),r]);return r
  g.SetRandomSeed=setseed;g.Random=draw
  self.lua.execute((GEN/label/'data/scripts/gun/gun.lua').read_text(encoding='utf8'))
  self.lua.execute((GEN/label/'data/scripts/gun/gun_actions.lua').read_text(encoding='utf8'))
  g.py_trace=lambda index,id:self.events.append([int(index),id])
  self.lua.execute('local original=play_action; play_action=function(a) py_trace(a.deck_index or -1,a.id);return original(a) end')
  g._clear_deck(False);g.gun.shuffle_deck_when_empty=shuffle
  self.lua.execute('state_from_game={};ConfigGunActionInfo_Init(state_from_game)')
  self.refs=[]
  for card in cards:
   g._add_card_to_deck(card.id,card.index,card.uses,card.identified)
   ref=g.deck[len(g.deck)];ref.mana=card.mana
   ref.custom_uses_logic=card.custom_uses
   if card.permanent:ref.permanently_attached=True
   self.refs.append(ref)
 def state(self):
  g=self.g
  def indices(table):return [int(table[i].deck_index) for i in range(1,len(table)+1)]
  return dict(deck=indices(g.deck),hand=indices(g.hand),discard=indices(g.discarded),
    uses=[int(a.uses_remaining) for a in self.refs],identified=[bool(a.is_identified) for a in self.refs],
    mana=g.mana,reloading=bool(g.reloading),start_reload=bool(g.start_reload),
    draw_attempts=int(g.state_cards_drawn),events=deepcopy(self.events),rng=deepcopy(self.rng_log))
 def cast(self,count,mana,frame,can_reload_at_end=False):
  self.frame=frame;self.g.gun.actions_per_round=count
  self.g._start_shot(mana);self.g._draw_actions_for_shot(can_reload_at_end);self.g._handle_reload()

 def sample(self,count,mana,frame):
  self.frame=frame;self.g._start_shot(mana)
  self.lua.eval('function(n) draw_shot(create_shot(n),true) end')(count)
  self.g.reloading=False;self.g._handle_reload()

def controls():
 rng=random.Random(20261023);checks=[];trace=[];totalstates=0
 for label in ('october2020','installed'):
  meta=json.loads((GEN/label/'METADATA.json').read_text());byid={a['id']:a for a in meta['actions']}
  def cards(ids,uses=None):
   return [Card(s,i,byid[s]['type'],byid[s].get('mana'),(uses[i] if uses else -1),True,DRAWS.get(s,0)) for i,s in enumerate(ids)]
  cases=[('ordered_terminal',cards(['LIGHT_BULLET','FREEZING_GAZE','X_RAY']),False,1),
   ('wrap_excludes_hand',cards(['LIGHT_BULLET','X_RAY','HORIZONTAL_ARC']),False,1),
   ('nested_multicast',cards(['BURST_2','BURST_3','LIGHT_BULLET','X_RAY','FREEZING_GAZE','BURST_4','LIGHT_BULLET']),False,1),
   ('eye_blood',cards(['FREEZING_GAZE','BLOOD_MAGIC','X_RAY']),True,123456789),
   ('finite_uses',cards(['X_RAY','FREEZING_GAZE','HORIZONTAL_ARC','LIGHT_BULLET'],[1,2,1,2]),True,0xffffffff),
   ('no_mana',cards(['X_RAY','FREEZING_GAZE','LIGHT_BULLET']),False,1),
   ('first27',cards([a['id'] for a in meta['actions'][:27]]),False,1),
   ('first30',cards([a['id'] for a in meta['actions'][:30]]),True,1)]
  for i in range(120):
   cs=cards([rng.choice(SUPPORTED) for _ in range(rng.randint(1,26))])
   for c in cs:
    c.uses=rng.choice([-1,-1,0,1,2]);c.identified=rng.choice([False,True]);c.custom_uses=rng.random()<.05
   cases.append(('random_%03d'%i,cs,bool(i%2),rng.getrandbits(32)))
  for name,cs,sh,ws in cases:
   py=Wand(cs,shuffle=sh,world_seed=ws,version=label)
   lua=Oracle(label,cs,sh,ws)
   for j in range(18):
    n=1 if name!='nested_multicast' else 2
    if name.startswith('random'):n=rng.randint(1,5)
    mana=(0 if name=='no_mana' else (rng.choice([0,25,100,1000]) if name.startswith('random') else 1000000))
    frame=60*j+(i if name.startswith('random') else 0)
    canend=bool(j%2)
    py.cast(n,mana=mana,frame=frame,can_reload_at_end=canend);lua.cast(n,mana,frame,canend)
    a,b=py.snapshot(),lua.state();totalstates+=1
    if a!=b:
     write_json(OUT/'ENGINE_FAILURE.json',dict(label=label,name=name,cast=j,cards=[vars(c) for c in cs],python=a,lua=b))
     raise AssertionError((label,name,j,{k:(a[k],b[k]) for k in a if a[k]!=b[k]}))
    trace.append(dict(build=label,case=name,cast=j,state=deepcopy(a)))
   checks.append(dict(build=label,case=name,snapshots=18,passed=True,casts=len(py.events),rng_draws=len(py.rng_log)))

  for sh in (False,True):
   cs=[Card('LIGHT_BULLET',i,0,0,-1,True) for i in range(83)]
   py=Wand(cs,shuffle=sh,world_seed=123456789,version=label)
   lua=Oracle(label,cs,sh,123456789)
   for j in range(100):
    n=rng.randint(1,30);frame=j*60
    py.sample_last(n,frame=frame);lua.sample(n,1000000,frame)
    a,b=py.snapshot(),lua.state();totalstates+=1
    if a!=b:
     write_json(OUT/'ENGINE_FAILURE.json',dict(label=label,name='W5_sample',cast=j,python=a,lua=b))
     raise AssertionError((label,'W5_sample',j,{k:(a[k],b[k]) for k in a if a[k]!=b[k]}))
    trace.append(dict(build=label,case='W5_sample_'+str(sh),cast=j,state=deepcopy(a)))
   checks.append(dict(build=label,case='W5_sample_'+str(sh),snapshots=100,passed=True,casts=len(py.events),rng_draws=len(py.rng_log)))
 # Independently published engine-provider vectors validate the shared RNG tape.
 original=json.loads((ROOT/'results/native_rng_source_20261016/CONTROL.json').read_text())
 rng_checks=[]
 for row in original['checks']:
  kind=row['kind']
  if kind=='published_draws':
   r=NativeRng(row['ws'],row['x'],row['y']);got=[r.draw(*p) for p in ((1,100),(1,1000),(0,100000),(0,1000))]
  elif kind=='published_state':got=seed_state(row['ws'],row['x'],row['y'])
  elif kind=='published_raw_step':got=step(row['state'])
  elif kind=='published_fixed_point':
   r=NativeRng(1,0,0);r.state=row['state'];got=[r.draw(*p) for p in ((1,100),(0,100000),(1,1000))]
  else:raise ValueError(kind)
  rng_checks.append(dict(kind=kind,passed=got==row['expected']))
 assert all(x['passed'] for x in rng_checks)
 write_json(GEN/'ENGINE_TRACES.json',trace)
 receipt=dict(status='PASS',lua_version=LuaRuntime().eval('_VERSION'),cases=len(checks),snapshots=totalstates,
  cases_by_build={label:sum(c['build']==label for c in checks) for label in ('october2020','installed')},
  case_seed=20261023,rng_provider_vector_groups=len(rng_checks),rng_provider_passed=sum(x['passed'] for x in rng_checks),
  source_actions=SUPPORTED,checks=checks,traces=dict(bytes=(GEN/'ENGINE_TRACES.json').stat().st_size,sha256=sha((GEN/'ENGINE_TRACES.json').read_bytes())),
  source_port_sha256=sha((ROOT/'scripts/wand_engine.py').read_bytes()),
  source_rng_sha256=sha((ROOT/'scripts/noita_native_rng.py').read_bytes()),
  limits='C++ effect callbacks stubbed; no native engine, physics, timing, scheduler, live-game or October RNG validation. Both Lua and Python share the public native RNG tape; Lua independently executes its original selection/removal, nesting and resource code. Only named action draw behavior ported, not every advanced action.')
 write_json(OUT/'ENGINE_VALIDATION.json',receipt)
 print(json.dumps({k:receipt[k] for k in ('status','lua_version','cases','snapshots','rng_provider_vector_groups','rng_provider_passed')}))
if __name__=='__main__':controls()
