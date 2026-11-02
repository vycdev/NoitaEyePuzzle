from m62_common import *
from m62_models import DOMAIN
from m62_stage_g import verify_package,run
import subprocess

def stage0():
 checkpoint('stage0_start')
 used=(ROOT/'results/marathon61_20261102/USED_M50_M60.md').read_text()
 m61=(ROOT/'results/marathon61_20261102/PROPOSALS.md').read_text()
 (R/'USED_M50_M61.md').write_text(used+'\n# M61 full catalogue, including roles\n\n'+m61)
 pins=['scripts/c1k1_eye_frame933.py','results/c1k1_eye_run_20261102/INPUT_RECEIPT.json','results/small_key_longjob_20261102/READABILITY_V3.md','results/b2_engine_repair_20261102/SLOT_PLAN.json','results/b2_engine_repair_20261102/A30_INTEGER_AUDIT.json','results/a30_legal_rules4_20261102/PACKAGE_FREEZE_L1.json','results/m61_gate_eye_20261102/EYE_FREEZE.json']
 p={x:sha(ROOT/x) for x in pins}
 assert p[pins[2]]=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 receipt=read(ROOT/pins[1]);assert receipt['packet_sha256']=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 frozen=subprocess.check_output(['git','show','ce8a6ed231b892944ab5910bcae180d5990883f3:results/m61_gate_eye_20261102/EYE_FREEZE.json'])
 assert hashlib.sha256(frozen).hexdigest()==p[pins[-1]]
 package=verify_package(pins[5]);audit=read(ROOT/pins[4])['rules']['L1']
 for n in ['engine','native']:assert sha(ROOT/audit[n+'_path'])==audit[n+'_sha256']
 write(R/'PINS.json',dict(files=p,framed_array_expected_sha256=receipt['packet_sha256'],array_not_opened=True,m61_freeze_commit='ce8a6ed231b892944ab5910bcae180d5990883f3',l1_package=package,a30_integer_audit_reverified=True))
 checkpoint('stage0_complete');run('stage0')

def proposals():
 checkpoint('stage1_start')
 common='Key (u,v,q): u,v each 0..26; q 0..82, shared by every body, reset per body. 60,507 nominal legal keys; no unnamed labels, multiplier, free table, corpus-selected key or crib. Alphabet A=deduplicate([u,v,0,...,26]); rank r. Base output deck sorts labels y=0..82 by (rank[y mod27],floor(y/27)). All reading route/naming parameters fixed or paid by u,v. Decode every key, every body; no map screen or source coordinates in solver. A27v3 plus physical legality. Incomplete capped search gives no exclusion.'
 specs=[
 ('K1','Keyword staircase ring','keyboard stenography tutor','EXTENSION','x <- x+(r(a)+1) mod83; emit D[x].','All increments 1..27 nonzero. Copies transport by D-conjugated translation. Cumulative circulation can flatten counts; this is a qualitative forecast only.','Keyword alphabets, DIFF and keyed deck naming are old; this exact small key prior is a disclosed extension.'),
 ('D4','Keyword pull-and-turn file','keyboard stenography tutor','EXTENSION','Emit current face at reader 3r(a). Move that face to top, then cut first face to bottom. Initial deck is the cubic reading route D[(i^3) mod83], rotated q.','The last emitted face moves to site82 outside the reader bank, so no doubles. Repeated source may reorganize files compatibly; a shifted isomorph is a falsifiable claim.','MTF/list updates are old; no new-family credit.'),
 ('K2','Keyword odd-stride sundial','sundial engraver','EXTENSION','x <- x+(3r(a)+1) mod83; emit even-index D followed by reversed odd-index D.','Increments1,4,...,79 nonzero. Copies transport by a conjugated translation. Near-flat cumulative circulation is only forecast.','Spaced banks and differential accumulation are old; bounded nonlinear reading order is the tested extension.'),
 ('R1','Squared-hour folded graticule','sundial engraver','NEW','x <- x+(r(a)+1)^2 mod83; deck reads index classes0,1,2 mod3, middle class reversed.','Squares1^2..27^2 are distinct and nonzero mod83. Copies have exact conjugated-translation maps. Uniformity is diagnostic only.','New scoped composition: keyword-ranked quadratic increments coupled to folded three-column labels; nearest old power labels/projective naming and DIFF are credited.'),
 ('D1','Keyword bank-preserving swap rack','warehouse picking engineer','EXTENSION','Emit face at reader3r(a); cut1 then in each of reader/complement groups swap positions r(a) mod n and (r(a)+u+v+1) mod n.','After cut1 the emitted reader leaves the bank; permutations preserve bank/complement. Repeat isomorphism and near-flat traversal are conjectures to test.','Near-class site swaps and natural deck orders are old; this is an explicitly bounded prior extension.'),
 ('D2','Keyword nested-prefix reverse rack','warehouse picking engineer','NEW','Use even/odd output deck. Emit reader3r(a); cut1; in bank and complement reverse first min(n,2+2*(r(a) mod12)) sites.','Cut1 then bank-preserving reflections forbid adjacent doubles. Repeated passage isomorphism is claimed conditionally and tested, with failure disqualifying it here.','New scoped complete prior: nested even prefixes selected by keyword rank in both reader and nonreader packets. Nearest sparse involutions/near-class and prefix reversals are old.'),
 ('R2','Cubic-route specimen register','botanical specimen registrar','NEW','x <- x+(r(a)+1)^3 mod83; emit base D[(x^3) mod83].','Cubing permutes F83 since gcd(3,82)=1. No increment zero. Copied text induces exact output conjugated translations. Near-flat output remains a diagnostic forecast.','New scoped complete composition: the same keyword rank determines cubic stepping with a fixed cubic natural label route; nearest power naming/DIFF are credited.'),
 ('D3','Rank-cut interleaved specimen register','botanical specimen registrar','NEW','Use folded three-column output deck. Emit reader3r(a); interleave first42 and last41 deck entries then cut r(a)+1.','Positive rank cut is conjectured to remove prior face from reader bank; test rather than assume. Copied prose may retain shifted isomorphs after equal interleaving histories; falsifiable.','New scoped complete key prior joining rank cuts and asymmetric42/41 interleaving with folded labels; nearest Faro/cut/keyword decks are credited.')]
 ledger=(ROOT/'notes/IDEAS.md').read_text();mp=(ROOT/'data/research-map.json').read_text();used=(R/'USED_M50_M61.md').read_text();rows=[];nov=[]
 for ID,name,persona,novel,rule,facts,nearest in specs:
  terms={'K1':['keyword','cumulative'], 'K2':['odd-stride','differential'], 'R1':['quadratic','folded'], 'R2':['cubic','keyword'], 'D1':['near-class','swap'], 'D2':['nested-prefix','reverse rack'], 'D3':['rank-cut','interleav'], 'D4':['move-to-front','MTF']}[ID]
  hits=[]
  for source,text in [('IDEAS',ledger),('map',mp)]:
   for term in terms:
    found=[(i+1,line[:240]) for i,line in enumerate(text.splitlines()) if term.lower() in line.lower()]
    hits.append(dict(source=source,term=term,total=len(found),first_matches=found[:8]))
  assert persona not in used
  exact={s:name.lower() in t.lower() for s,t in [('IDEAS',ledger),('map',mp)]};assert not any(exact.values())
  rows.append(dict(id=ID,name=name,persona=persona,novelty=novel,key_domain=DOMAIN,key_bits=math.log2(DOMAIN),key_spec=common,rule=rule,hard_fact_claims=facts,symbol_range='Labels always0..82; repeated single-letter traversal witnesses all83 labels for cumulative models; finite packets need not cover every label.',near_flat_claim='Diagnostic forecast, not a hard fact or a fitted threshold; record occupancy of every fresh packet.',shifted_isomorph_test='Every one of the18 planted34-character nonzero-offset copy pairs must preserve equality pattern. This strong claimed compatibility is mandatory for Stage3.',concrete_decode_test='Whole-key census (u,v,q); source and passage coordinates withheld. Two plants/two904 nulls sealed; pilots require both plants>=98% plus equivalence and no null admission. Full-domain120s cap.',nearest_prior=nearest,exact_duplicate=exact))
  nov.append(dict(id=ID,review=hits,scope=nearest))
 write(R/'NOVELTY.json',dict(rows=nov,ledger_sha256=sha(ROOT/'notes/IDEAS.md'),map_sha256=sha(ROOT/'data/research-map.json'),personas_are_one_authors_reasoning_roles=True))
 write(R/'PROPOSALS.json',dict(common=common,rows=rows,books=[174,219,103,2814],pilots=[62,140],before_any_synthetic_test=True,claims_scope='NEW means exact complete construction absent from local ledger/map, not new primitives or worldwide novelty. Four extensions explicitly pay their prior overlap.'))
 write(R/'PROPOSALS_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),proposals_sha256=sha(R/'PROPOSALS.json'),model_sha256=sha(ROOT/'scripts/m62_models.py'),new=4,extensions=4,personas=4,before_any_synthetic_test=True))
 checkpoint('stage1_complete');run('stage1')
if __name__=='__main__':globals()[sys.argv[1]]()
