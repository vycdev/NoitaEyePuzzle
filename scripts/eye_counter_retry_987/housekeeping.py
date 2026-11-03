"""Lane-1 ledger integration and existing map-node update; no research inputs."""
import hashlib,json
from common import *
def main():
 clock('housekeeping_start');ideas=ROOT/'notes/IDEAS.md';old=ideas.read_text();folded=[];blocks=[]
 pending=ROOT/'notes/pending'
 for p in sorted(pending.glob('*_IDEAS_ROWS.md')) if pending.exists() else []:
  raw=p.read_bytes();digest=hashlib.sha256(raw).hexdigest();marker='<!-- step987 fold '+p.name+' sha256:'+digest+' -->'
  if marker not in old:
   text=raw.decode().replace('](../','](');blocks.append(marker+'\n'+text)
  folded.append(dict(path=str(p.relative_to(ROOT)),sha256=digest));p.unlink()
 summary='''## Daily summary — November 3, 2026 (UTC), step 987

We inspected both supplied versions of Noita and verified that creating the main game object writes zero to the number that can block Eye placement.
The independent tools and test examples passed, but unidentified objects and copies still prevent a complete account of that number during ordinary play.
We recovered game-script bindings and the class that clears the side flags, and updated the owner's Windows watch instructions.
Other lanes completed one text-menu search and three random-table seed searches without readable Eye text, and their pending records are now included below.
No Eye message was read or decoded in this static run, and the next agent task is to prepare a passive Windows logging script.

## Step 987 — Controlled static Eye counter census and lifecycle retry

|Date / tier / ID|Hypothesis and expected observation|Test|Outcome and numbers|Limits|
|---|---|---|---|---|
|2026-11-03 / Tier1 /987-october|Independent code discovery plus local/call-context origins finds the known Game writers and retains unresolved accesses.|Whole virtual text, entry/direct/relocation/export roots plus sweep;16 synthetic cases/build, real anchors and done-byte sets.|UNCLEAR / CONTROLS_PASS;947 accesses:2 GAME,483 NOT_GAME,462 UNKNOWN;1 proved scalar zero at0x5bc846;148 unknown scalar writers;1025 range candidates.|Complete Game writer set and ordinary positive values UNKNOWN; no Eye input or cipher experiment. [Report](EYE_SUPPRESSION_COUNTER_RETRY_20261103.md).|
|2026-11-03 / Tier1 /987-current|Independent current bytes reproduce the field role and map the writer partner.|Fresh current discovery/provenance with+0xc0 and its own slot/getter; matched real anchors.|UNCLEAR / CONTROLS_PASS;3420 accesses:3 GAME,2424 NOT_GAME,993 UNKNOWN;1 proved scalar zero at0x635da6;517 unknown scalar writers;1067 range candidates.|Byte similarity supplies only candidate partners for unidentified objects; known constructor role maps the proved zero.|
|2026-11-03 / Tier1 /987-ghidra|Separated saved-project phases provide an independent typed check within90minutes.|RTTI/function/reference phases, optional Parameter ID, targeted full/normalized output and Sleigh checks.|UNCLEAR / CORE_PHASES_COMPLETE;1028 requests:1025 full+3 normalized;2 resolved Game agreements;1 context disagreement;3 boundary differences;1489 byte matches,4 pseudo-only.|Parameter ID outer timeout990.113s;1486 joint UNKNOWNs do not confirm a type;Game RTTI/vtable/destructor UNKNOWN.|
|2026-11-03 / Tier1 /987-bindings-lifecycle|Literal Lua macros and reset RTTI identify entry paths and counter semantics.|Cached-import call tracking;4 independent Lua macro controls;1174/1585 scalar/range path records;developer label search.|UNCLEAR / API_CONTROLS_PASS;255/375 proved Lua bindings;GameLogSystem reset virtual slot2 in both builds;dev ctor0x5e37d0/zero0x5e3946 and2 getter aliases.|No field name, ordinary nonzero writer or event-specific reset proved;owner Windows watch remains needed;no readable Eye text.|

NEXT: Build a passive WinDbg logging script with singleton rebinding and verified field-write breakpoints for the owner's separate Windows watch.

'''
 if '## Step 987 — Controlled static Eye counter census' not in old:ideas.write_text((summary+old+'\n\n'+'\n\n'.join(blocks)).rstrip()+'\n')
 elif blocks:ideas.write_text((old+'\n\n'+'\n\n'.join(blocks)).rstrip()+'\n')
 p=ROOT/'data/research-map.json';data=json.loads(p.read_text());node=next(n for n in data['nodes'] if n['id']=='eye-suppression-static-pilot')
 node.update(rule='Owner retry987 permits an independent Capstone census after supplied-anchor, done-writer and planted spill controls; Ghidra is a separately checkpointed second method. Unresolved aliases/copies never count as writer absence.',observed='Step983 pilot exported0/6 anchors before its45-minute cap. Retry987 passes both census controls: October947 accesses/462 UNKNOWN/148 unknown scalar writers;current3420/993/517;one proved constructor zero each at0x5bc846/0x635da6. Ghidra core phases finish;1028 function requests yield1025 full+3 normalized outputs;all1489 candidate byte decodes agree,4 pseudo-only. Lua bindings255/375;GameLogSystem reset slot2 identified.',limits='Complete Game writer identity, semantic field name and ordinary-unmodded positive values remain UNKNOWN;1025/1067 possible ranges retained. Parameter ID timed out at990.113s. No Eye ciphertext extraction, decoding, cipher SIGNAL or recovery credit.',next="Prepare a passive WinDbg logging script from the verified addresses and singleton-rebinding rules for the owner's separate Windows watch.",revisitWhen='New explicit direction, a named/typed nonzero writer or copy path, or an owner-captured field write and call stack supplies a concrete lifecycle lead.',description='Pinned static scans prove constructor zeroing and the signed positive placement gate, while all remaining object/copy uncertainties stay visible. The side resets belong to GameLogSystem;published nine-message contents and order are unchanged, and all-nine coexistence in an ordinary run remains unresolved.')
 node['evidence']=[e for e in node['evidence'] if not e['path'].startswith('results/eye_counter_retry_987_20261103/') and e['path']!='notes/EYE_SUPPRESSION_COUNTER_RETRY_20261103.md']+[dict(path='notes/EYE_SUPPRESSION_COUNTER_RETRY_20261103.md',label='Controlled two-build census, checkpointed Ghidra and lifecycle limits'),dict(path='results/eye_counter_retry_987_20261103/LIVE_WATCH.md',label='Updated owner-only Windows watch')]
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 scope=json.loads((OUT/'SCOPE.json').read_text());scope['owned']+=['data/research-map.json','research-map.html'];dump(OUT/'SCOPE.json',scope)
 dump(OUT/'HOUSEKEEPING.json',dict(folded_pending=folded,preserved_pending_content_except_relative_link_fix=True,AGENTS_md_changed=False,protected_lane_product_contents_opened=False))
 clock('housekeeping_complete',folded_pending=len(folded))
if __name__=='__main__':main()
