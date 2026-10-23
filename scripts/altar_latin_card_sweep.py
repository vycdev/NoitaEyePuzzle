"""Reuse the October23 card-trick sweep with the20 art-only S candidates.

No algorithm, family, usage, frame, alphabet or key expansion changes.
Historical source/receipts remain untouched. Scalar summaries are compact;
full results, configurations and readings live in ignored generated/sweep.
"""
import argparse,json
from datetime import datetime,timezone
from pathlib import Path
import card_trick_key_sweep as sweep
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'results/altar_latin_and_magick_20261023'
OUT=BASE/'sweep'
GEN=BASE/'generated/sweep'
SELECT=BASE/'KEYWORD_SELECTION.json'
ORIGINAL=sweep.save

def target(name):
 if name.startswith('generated/'):return GEN/name[len('generated/'):]
 if name.startswith('RESULT_'):return GEN/name
 return OUT/name

def save(name,obj,compact=False):
 p=target(name);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf8',newline='\n') as f:json.dump(obj,f,ensure_ascii=True,separators=(',',':'));f.write('\n')
def load(name):return json.loads(target(name).read_bytes())
def setup():
 selection=json.loads(SELECT.read_bytes())
 assert len(selection['top20'])==20
 sweep.OUT=OUT;sweep.GEN=GEN;sweep.CANDIDATES={r['candidate']:r['literal_key'] for r in selection['top20']}
 sweep.DEADLINE=datetime(2026,10,23,18,5,2,tzinfo=timezone.utc)
 sweep.save=save;sweep.load=load
 return selection

def prepare():
 setup();OUT.mkdir(parents=True,exist_ok=True);GEN.mkdir(parents=True,exist_ok=True)
 # Pin wrapper and art-only selection BEFORE known-key controls and Eye access.
 save('ADAPTER.json',dict(declared_utc=sweep.utc(),wrapper_sha256=sweep.sha(Path(__file__).read_bytes()),reused_sweep_sha256=sweep.sha((ROOT/'scripts/card_trick_key_sweep.py').read_bytes()),selection_sha256=sweep.sha(SELECT.read_bytes()),parent_scope_sha256=sweep.sha((BASE/'SCOPE.json').read_bytes()),change='Only20 literal candidates, new owned output locations and current bounded deadline. Same13 families,3 key usages, alphabets, frames, variants, known-key controls, invalid-token and reencryption rules. No unknown key fitting.',input='Previously exposed canonical data/derived/messages.json only after prepare controls; no fresh holdout or reserved raw access.',inspection='Read one highest-priority distinct full output for each candidate/family/usage pair, plus every complete valid text. Compress runs of UNKNOWN for display while preserving positions/counts. This780-pair reading is smaller than previous top3+longest policy; original larger selection packets retained ignored.',success='Sustained Finnish/English with valid intended slots and exact ordinary from-text reencryption; isolated fragments are not success.',gate_credit=0))
 sweep.prepare()

def run(candidate):
 setup();adapter=load('ADAPTER.json')
 assert adapter['wrapper_sha256']==sweep.sha(Path(__file__).read_bytes())
 assert adapter['selection_sha256']==sweep.sha(SELECT.read_bytes())
 assert adapter['reused_sweep_sha256']==sweep.sha((ROOT/'scripts/card_trick_key_sweep.py').read_bytes())
 assert not target('RESULT_'+candidate+'.json').exists(),'Preserve completed candidate'
 sweep.run(candidate)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['prepare','run']);p.add_argument('--candidate');a=p.parse_args()
 if a.mode=='prepare':prepare()
 else:run(a.candidate)
