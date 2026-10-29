"""Step334 pilot and, only if gated, frozen serial main and clean replay."""
import json,time,hashlib,math,sys
from pathlib import Path
from clock import checkpoint
from pipeline import *

def dump(p,x):Path(p).write_bytes(canon(x)+b'\n')
def pin_code():
 files=['machine.py','returns.py','scoring.py','detector.py','detect.cjs','null.cjs','pipeline.py','factory.cjs','source_adapter.cjs','source_key.cjs','core8_key.cjs','clock.py','barrier.py','run.py','INPUT_PINS.json','BARRIER.json']
 return [filepin(O/x) for x in files]
def assert_pins(pins):
 for old in pins:assert filepin(ROOT/old['path'])==old,old['path']
def freeze():
 checkpoint('before_protocol_freeze',reserve=900)
 b=json.loads((O/'BARRIER.json').read_text());assert b['regeneration_bytes_equal'] and b['reconstructed_report_equal'] and all(b['mutations_rejected'].values())
 p={'start_utc':'2026-10-29T22:00:56Z','deadline_utc':'2026-10-30T01:00:56Z','fixture_namespace':334000000,'pilot_ids':ids(334010100,8),'main_ids':ids(334100000,64),'language':'trial modulo 9 residues 0..2 EN, 3..8 FI, first 4 or 32 of each, interleaved', 'source':'271 A+BE3; EDIT_NAMESPACE=271000000; TB3 edited source, nine pinned books and opening tree; 304 TC16 base, corresponding RA12 TC8 core','alphabet_orders':['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '],'body_lengths':LENGTHS,'pair_prefix_lengths':PREFIX,'opening_positions':OPEN,'laws':{'LF3':'TC8 persistent action; reader index (h_old+h_new-a) mod A; two zero-padded decoded history letters; ephemeral previous-output exclusion with first nonreader site; emit then update using plaintext action; reset each body','K0':'same TC8 actions/deck/read/source, current input directly selects reader; same guard and reset','TB3':'paired TC16 actions, direct reader, same guard and reset'},'null':'304 block law: fixed opening/fork positions; one common feasible block label permutation; 2048 symmetric proposals including skipped infeasible labels; histogram-conditioned whole residual shuffle up to 100000 attempts; no mixing or uniformity claim; RNG SHA256-seeded 271-tag generator with trial/arm; one null per original', 'definitions':{'returns':'lag1 follows first mismatch; positive common prefix; E8=sum hits lag1..8 / sum hits lag1..32, exact rational tie; maximal runs clipped at 64 and full suffix separately; d24 template 4 unequal, 4 equal, 4 unequal, 13 equal','marginals':'four bins 1-4,5-8,9-16,17-32; half-count log weighted slope at 2.5,6.5,12.5,24.5; ratio per scoring.py, zero denominators None, nonzero/zero positive infinity','scalars':'whole packet label flatness; post-opening b, block-excluded bc; respective adjacent-pair T values; EW midrank correlation; per-body centered cross C6; scoring.py','quantiles':'nearest rank ceil(p*n), p=.025 and .975; omit None, order +infinity above finite values','structure':'shared pinned canonical_saved_card_census/counters.py structure_count; node cap 20 million; UNKNOWN does not satisfy floor; independent detector and physical arrows','floors':C.FLOORS,'reference':REF},'pilot_gate':'8 matched groups 4EN/4FI plus nulls; physical and null invariants and dual counters pass, no doubles; plugin exact sign power at 64 >=.80, predicted nonzero sign floor <=.01, conservative runtime forecast plus 900s reserve fits', 'main':'64 groups 32EN/32FI, 3 originals and 3 matched nulls each; no replacement; exact sign LF3 E8<K0, p<.01 after exact ties excluded; zero doubles, all six floors >=7 and ten separate references contained in nearest rank intervals; no null p calibration', 'pins':pin_code()}
 dump(O/'PROTOCOL.json',p);checkpoint('protocol_frozen',reserve=900);return p

def stage(label,trial_ids):
 checkpoint(label+'_start',reserve=900);t0=time.monotonic();groups=[]
 for t in trial_ids:
  checkpoint(label+'_group_'+str(t),reserve=900);groups.append(generate(t))
 raw=G/(label+'_originals.json');dump(raw,groups);closed=G/(label+'_closed.jsonl');n=export(groups,closed)
 seal={'stage':label,'raw':filepin(raw),'closed':filepin(closed),'records':n,'initial_report':'sealed, inference and reference comparison not yet performed'}
 dump(O/(label.upper()+'_INITIAL_REPORT.json'),seal);dump(O/(label.upper()+'_SEAL.json'),{'raw':seal['raw'],'closed':seal['closed'],'initial_report':filepin(O/(label.upper()+'_INITIAL_REPORT.json')),'records':n,'inference_started':False})
 checkpoint(label+'_sealed',reserve=900);rows=validate(closed,trial_ids)
 return rows,groups,time.monotonic()-t0

def main():
 p=freeze();pins=p['pins'];checkpoint('pilot_before',reserve=900);pilot,_,elapsed=stage('pilot',p['pilot_ids']);assert_pins(pins)
 result=report(pilot);pw=pilot_power(result['signs']);expected_nonzero=math.floor(64*(1-pw['tie_rate']));pw['n64_forecast_nonzero_floor']=2**-expected_nonzero;pw['forecast_seconds']=elapsed*8*3;pw['forecast_basis']='three times scaled observed generation, export, full validation and null replay; includes complete regeneration; delivery reserve 900s separate';pw['pilot_elapsed_seconds']=elapsed
 nullok=all(c['doubles']==0 and c['unknown_closure']==0 for c in result['cells'].values());pw['physical_null_and_dual_checks']=nullok;pw['gate_pass']=nullok and pw['n64_plugin_power']>=.8 and pw['n64_forecast_nonzero_floor']<=.01
 dump(O/'PILOT.json',{'result':result,'power':pw});q=checkpoint('pilot_complete',reserve=900)
 if not pw['gate_pass']:
  dump(O/'VERDICT.json',{'verdict':'TOO_WEAK_TO_TELL','reason':'pilot physical power or floor gate did not pass','pilot':pw,'main_groups':0});return
 if q['remaining_seconds']<pw['forecast_seconds']+900:
  dump(O/'VERDICT.json',{'verdict':'CAPPED','reason':'measured conservative main, regeneration and delivery forecast exceeds remaining cap','pilot':pw,'main_groups':0});return
 assert_pins(pins);dump(O/'MAIN_PROTOCOL.json',{'protocol_sha256':filepin(O/'PROTOCOL.json'),'trial_ids':p['main_ids'],'n_groups':64,'packets':384,'before_draw':True,'pins':pins});checkpoint('main_frozen',reserve=900)
 rows,groups,_=stage('main',p['main_ids']);assert_pins(pins);res=report(rows);dump(O/'MAIN.json',res);checkpoint('main_analysis_complete',reserve=900)
 checkpoint('before_clean_regeneration',reserve=900);again=[generate(t) for t in p['main_ids']];raw=G/'main_regenerated_originals.json';dump(raw,again);assert raw.read_bytes()==(G/'main_originals.json').read_bytes();closed=G/'main_regenerated_closed.jsonl';export(again,closed);assert closed.read_bytes()==(G/'main_closed.jsonl').read_bytes();rebuilt=finalize(closed,p['main_ids']);assert canon(res)==canon(rebuilt)
 dump(O/'REGENERATION.json',{'groups':64,'originals':192,'nulls':192,'raw_match':True,'closed_match':True,'report_match':True,'raw':filepin(raw),'closed':filepin(closed),'report_sha256':hashlib.sha256(canon(rebuilt)).hexdigest(),'no_clock_metadata_in_scientific_bytes':True});checkpoint('regeneration_complete',reserve=900)
 dump(O/'VERDICT.json',{'verdict':res['decision']['verdict'],'components':res['decision'],'signs':res['signs'],'coverage':res['cells']['LF3/original/pooled']['coverage_count'],'floors':res['cells']['LF3/original/pooled']['floors'],'main_groups':64,'pilot':pw});checkpoint('science_complete',reserve=900)
if __name__=='__main__':main()
