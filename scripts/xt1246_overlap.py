"""Late structural replay of the frozen Stage2 literal-copy model.

No key, source letters, language model, threshold or cipher parameter is fit.
This checks a universal consequence of two already frozen original windows.
"""
from xt1246_laws import *
from xt1246_contrast import signature
A=[6,67,7,70,34]
B=[6,81,7,84,26]
UNION=[6,67,7,70,40]
def freeze():
 clock('stage2_late_overlap_replay_freeze')
 s=laws()['S3'];tags={(*w['left'],*w['right'],w['length'])for w in s['windows']};assert tuple(A)in tags and tuple(B)in tags
 # This is fixed from published source coordinates before reading any saved
 # Stage2 packet in this verification. Original roots remain unchanged.
 dump('OVERLAP_REPLAY_FREEZE1246',dict(utc=utc(),deadline_utc=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=39)).isoformat(),stage2_budget='Conservatively charge60s for original roots and39min for this late structural replay, including waiting for ownedsyntheticworkers. Total<=40min; the four-hour taskclock is neverreset.',source=pin(__file__),original_windows=[A,B],forced_union=UNION,laws=load(R/'TIELAWS1246.json')['admissible'],prediction='If source classes force the40letterunion equal, anycommonfixedper-letterpermutation encoder must make the two ciphertext40windows isomorphic. If they are isomorphic, report a conflict with inherited maximality metadata rather than excluding the model.',proof='Write each entry state as a bijection H. For one common word w, emissions are H_left(f_t(w)) and H_right(f_t(w)), with the same deterministic f_t. The fixed glyph permutation H_right o inverse(H_left) maps every emission. Two overlapping literal copies at one alignment join to a literal copied union. This needs neither involutivity, shared entry states, a crib, nor any language assumption.',controls='All28storedknownkeypositiveplantsperlaw must have the literal40union and exactly matching ciphertext partitions;4faultsperlaw must be rejected before any savedStage2actualpacket is opened.',actual_access='Late posthoc replay of the same frozen Stage2model/source constraints on its saved authorized ciphertext-only packets and16matchedcontrols. No new fitted step, decoder, Eye plaintext, key search or statisticalprediction claim. Original root receipts remain historical; late stage ordering is explicit and charged within the four-hour clock.',original_stage2=pin(R/'CONTRAST1246.json'),scope='Necessary structural condition only. A rejection excludes the joint literal-copy/fixed-per-letter-bijective-action hypothesis. A survivor is not fullSAT. No actualdecodecall is authorized here.'))
 checkpoint('EXTRATIES1246 freeze late Stage2 overlapping-copy structural replay')
def certificate(ct):
 b,s,c,t,n=UNION;fwd={};rev={}
 for j in range(n):
  x,y=ct[b][s+j],ct[c][t+j]
  if x in fwd and fwd[x][0]!=y:
   old,off=fwd[x];return dict(status='UNSAT',reason='one source ciphertext glyph would map to two target glyphs in forced literal-copy union',union=UNION,offsets=[off,j],left_cells=[[b,s+off],[b,s+j]],right_cells=[[c,t+off],[c,t+j]],left_glyph=x,right_glyphs=[old,y])
  if y in rev and rev[y][0]!=x:
   old,off=rev[y];return dict(status='UNSAT',reason='two source ciphertext glyphs would map to one target glyph in forced literal-copy union',union=UNION,offsets=[off,j],left_cells=[[b,s+off],[b,s+j]],right_cells=[[c,t+off],[c,t+j]],left_glyphs=[old,x],right_glyph=y)
  fwd[x]=(y,j);rev[y]=(x,j)
 return dict(status='SURVIVES',union=UNION,partition_equal=True)
def run():
 clock('stage2_late_overlap_replay_controls');freeze=load(R/'OVERLAP_REPLAY_FREEZE1246.json');assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat(freeze['deadline_utc']);assert pin(__file__)==freeze['source'];rows=[]
 for law in freeze['laws']:
  d=partition(law);b,s,c,t,n=UNION;forced=all(d.find((b,s+j))==d.find((c,t+j))for j in range(n));assert forced,law
  controls=[]
  for i in range(28):
   p=load(G/'evaluator'/f'known_{law}_{i}.json');assert p['plain'][b][s:s+n]==p['plain'][c][t:t+n];assert certificate(p['ct'])['status']=='SURVIVES';controls.append(dict(case=i,literal_union=True,ciphertext_union_isomorphic=True))
  faults=[]
  for i in range(4):
   p=load(G/'evaluator'/f'known_{law}_{i}.json');bad=[a.copy()for a in p['ct']];bad[c][t+1]=bad[c][t];cert=certificate(bad);assert cert['status']=='UNSAT';faults.append(dict(case=i,rejected=True))
  rows.append(dict(law=law,union_forced=True,known_controls=controls,faults=faults))
 dump('OVERLAP_CONTROLS1246',dict(utc=utc(),rows=rows,known_per_law=28,faults_per_law=4,gate_credit=0))
 clock('stage2_late_overlap_replay_actual_start')
 original=load(R/'CONTRAST1246.json');certs=[]
 for old in original['rows'][0]['cases']:
  p=ROOT/old['input']['path'];assert pin(p)==old['input'];ct=load(p)['ct'];certs.append(dict(packet=old['packet'],certificate=certificate(ct),input=old['input']))
 assert len(certs)==17
 result=dict(utc=utc(),late_posthoc_stage2_replay=True,original_windows=[A,B],forced_union=UNION,laws=[dict(law=r['law'],Eye=certs[0]['certificate']['status'],parent_deaths=sum(c['certificate']['status']=='UNSAT'for c in certs[1:9]),shuffle_deaths=sum(c['certificate']['status']=='UNSAT'for c in certs[9:]),verdict='INVERSE'if certs[0]['certificate']['status']=='UNSAT'else'UNRESOLVED_MAXIMALITY_METADATA_CONFLICT')for r in rows],cases=certs,scope='Pure necessary fixed-law structural replay. Counts are separate from the original weakroot and reducedinvolutionroot. Ifallreject, matchednulls inherit unionciphertextcells protected inStage2, so this is no contrast or cipherSIGNAL. A no-key contradiction cannot be repaired by a strongerdecoder or an alternate naming.',no_Eye_key_fit=True,no_Eye_plaintext_decode=True)
 dump('OVERLAP_REPLAY1246',result);print(json.dumps(result['laws']),flush=True);clock('stage2_late_overlap_replay_complete');checkpoint('EXTRATIES1246 seal overlapping-copy structural certificates and scope')
if __name__=='__main__':globals()[__import__('sys').argv[1]]()
