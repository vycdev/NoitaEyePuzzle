"""Step903 execution adapter. Frozen901 scientific files remain byte-identical."""
import common901 as frozen
import hashlib, datetime, time, json, subprocess, os
from pathlib import Path
frozen.START=datetime.datetime(2026,11,2,12,44,33,tzinfo=datetime.timezone.utc)
def seed903(tag):
    # The sole inherited key factory embeds a namespace; redirect it before RNG use.
    if tag.startswith('901|inherited-I-key|'):tag='903|'+tag[4:]
    assert tag.startswith('903|'),tag
    return int.from_bytes(hashlib.sha256(tag.encode()).digest(),'big')
frozen.seed=seed903
from common901 import *
SCOPE='Finnish not graded; credit English-scoped.'
def studybook(i,language='en'):
    from source901 import getbook
    return getbook('study',2*i+(language=='fi'))
def verdict(r):
    a=r['parent'];p=r['paired']['joint']['p']
    if a['joint_rate']>=a['floor'] and p<.01:return 'HOLDS'
    if a['joint95'][1]<a['floor'] or p>=.01:return 'FAILS'
    return 'UNRESOLVED'
def label903(cells=None,errors=(),agreement=True):
    if errors:return 'FAILED_CONTROL'
    if not agreement:return 'REBUILD_DISAGREES_EN'
    if cells is None:return 'BUILD_BLOCKED'
    if cells['U1/DRF_I']!='FAILS':return 'UNPOWERED'
    if cells['U1/HDR_I']=='FAILS':return 'RED_TEAM_FAILS'
    if cells['U1/HDR_I']=='UNRESOLVED':return 'RED_TEAM_UNRESOLVED'
    if cells['U2/HDR_I']!='HOLDS':return 'RED_TEAM_SPLIT'
    if cells['U1/HDR_K']==cells['U2/HDR_K']=='HOLDS':return 'BOTH_MACHINES_HOLD'
    return 'RED_TEAM_HOLDS'
def build():
    clock('BUILD_BEFORE');t=time.monotonic()
    commands=[(['observer899.cpp'],'observer'),(['source901.cpp'],'source'),
              (['vendor/core751.cpp','vendor/walk770.cpp','vendor/core759.cpp'],'vendor'),
              (['vendor/native879.cpp'],'native879'),(['inverse901.cpp'],'inverse901')]
    for files,name in commands:
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*files,'-o',str(G/(name+'.dylib'))],cwd=P,check=True)
    charge('build',t);clock('BUILD_CHECKPOINT')
if __name__=='__main__':build()
