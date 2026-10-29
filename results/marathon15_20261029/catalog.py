from common import *
import re
def main():
    clock('Stage1 before overlap and idea catalog')
    ledger=ROOT/'notes/IDEAS.md';mp=ROOT/'data/research-map.json'
    text=ledger.read_text();mapdata=json.loads(mp.read_text())
    patterns=['linked transposition','domino','porous chamber','banded','nearest-neighbor','star transposition','shared four-site','IM12-W1','IM12-O4','IM11-','IM14-','IM13-','107','refrain','S01F']
    hits={p:[dict(line=i,text=s[:450]) for i,s in enumerate(text.splitlines(),1) if p.lower() in s.lower()][:16] for p in patterns}
    map_hits=[]
    def inspect_map(z,path='root'):
        if isinstance(z,dict):
            for k,v in z.items():inspect_map(v,path+'.'+k)
        elif isinstance(z,list):
            for i,v in enumerate(z):inspect_map(v,path+'['+str(i)+']')
        elif isinstance(z,str):
            found=[p for p in ['domino','linked transposition','porous chamber','two-class','butterfly','marathon','shared four-site','action bank'] if p in z.lower()]
            if found:map_hits.append(dict(path=path,matched=found,excerpt=z[:500]))
    inspect_map(mapdata)
    save('OVERLAP.json',dict(inputs=[pin(ledger),pin(mp)],ledger_lines=len(text.splitlines()),map_top_keys=list(mapdata),patterns=hits,map_matches=map_hits,excluded=['QM8','TS4 frame length','WH2/WH8','107 action-bank family','route-lock favoured-face bias','source refrain'],scope='Exact fixed key priors below differ from reviewed implementations. Locality, sparse actions, classes and healing are not broad new families. Full ledger/map parsed on exact paths; no scratch/results traversal.'))
    # Each paragraph addresses the fixed-passage premise and all four tails.
    data=[
    ('DW','Polymer reptation physicist','Linked transposition chain',True,5,5,
     'Keep the TC common shuffle and partition, but make each sixteen-swap letter transcript a walk: the next swap starts at the previous endpoint. This is still one fixed permutation per letter, so a shared passage transports one fixed label map. Connected support should leave longer quiet reader paths than sixteen independently placed swaps, increasing Lmax; lower effective displacement can raise S2 and b, while E8 may become earlier rather than later. The run tail is the sole targeted benefit; those adverse shifts remain visible.',
     'TC has independent transposition endpoints; no linked-endpoint sixteen-edge transcript found. Not the shared four-site core: no common small support and every letter has its own walk.'),
    ('SR','FPGA placement engineer','Spatial ring switches',True,5,4,
     'Replace the random common within-class permutation by one forward step on two quenched site rings, and use sixteen adjacent ring swaps per letter with rare cross-ring switches. Each accepted letter permutation is fixed, preserving copied-passage maps. Slowly transported spatial disturbance patches may create longer return runs and higher S2; retained class bias may raise b, while a patch moving past a reader may spread late returns and lower E8. Locality is a hypothesis, not a promise that support heals.',
     'IM12-W1 uses per-letter rotations on two rings, and AT uses one adjacent matching. This combines a common one-step rotation with an ordered sixteen-swap local circuit; no identical tested prior found.'),
    ('PC','Island biogeographer','Six porous chambers',True,4,5,
     'Split the forty-one and forty-two site regions into three chambers each; common within-chamber mixing and one portal cycle connect all six, while each letter has sixteen mostly within-chamber swaps. The actions remain fixed and noncommuting, so copied passages retain a fixed label map. Metastable chamber occupancy can make return runs longer, raise S2 and b, and spread late returns enough to lower E8. More than two effective classes may overshoot flatness, so all card scalars must be reported.',
     'TC has two regions; B4 has one cross-region receptor with dense whole-region mixing. Here there are six mesoscopic random chambers and one six-way common portal cycle, with no four-site fixed core or selected action bank.'),
    ('BR','Board-game shuffling auditor','Balanced cut bridges',True,3,4,
     'Give every letter a fixed pair of equal-length block cuts whose signed displacements sum to zero, plus TC transport. Fixed actions keep passage maps; balanced local motion could lower b and extend quiet run intervals, with S2 likely higher and E8 uncertain. This differs from erasing a previous action: no history or inverse lease is consulted.',
     'Old BR rotates a run and BX swaps blocks; the paired zero-net-displacement constraint is a new key prior, but broad block-permutation extension.'),
    ('GI','Oral-formulaic epic editor','Grammatical inverse pairs',True,3,4,
     'Pair selected plaintext categories at key time and constrain their actions to be mutual inverses, retaining fixed letter readers and legal no-double rejection. A shared passage still has a fixed action. Natural alternating endings might cancel local disturbance, extending runs and moving E8 later; low mixing risks larger b and S2. This depends on category priors and must not infer categories from Eye text.',
     'IM10-RC recycles an inverse based on previous input. This is a static inverse-paired alphabet action prior, not an online cancellation rule.'),
    ('WP','Polymer reptation physicist','Self-avoiding transcript',True,3,3,
     'A letter uses a fixed sixteen-edge self-avoiding site walk. Copied passages retain exact maps because the walk is key-time only. Support becomes a simple seventeen-site cycle; quiet reader paths may lengthen runs, likely raising S2 and b and making E8 earlier. This is not selected because it is close to DW and would spend the menu on a correlated support-size variant.',
     'Extension of new DW; no independent novelty credit beyond the changed walk conditioning.'),
    ('LP','Polymer reptation physicist','Lollipop support graph',True,3,3,
     'Each fixed letter action walks a short cycle then a long stem in site space. A copied passage has a fixed map. A trapped stem may increase long quiet runs and S2, preserve high b, and broaden E8, but common shuffles can erase the intended geometry. This needs a graph-preserving common action rather than merely drawing graph-shaped swaps.',
     'No lollipop graph site-action prior found; graph mixing and sparse transpositions are older families.'),
    ('TT','Polymer reptation physicist','Tension threshold',False,2,2,
     'A running decoded charge releases queued swaps at a threshold. Shared passages have fixed actions only when the hidden charge matches, so structure is at risk. Bursty release could lower E8, extend long returns, and raise b and S2 between bursts. Saturating work and charge queues overlap ER3/CB/PD; do not execute an exact alias.',
     'Existing ER3, CB and queued-release mechanisms cover the central idea; rejected conceptual overlap.'),
    ('EC','FPGA placement engineer','Edge-colour circuit',True,3,3,
     'A letter is a fixed ordered product of two of five perfect matchings on a quenched cubic-plus graph. Passage maps survive without a clock or history switch. Large structured support could reduce S2 and E8, while graph bottlenecks lengthen runs and preserve b; the direction depends on the graph and no parameter is selected here.',
     'O1 butterfly has layered xor topology; a sparse edge-coloured nonbinary graph is a different fixed circuit prior.'),
    ('DU','FPGA placement engineer','Duplicated defect rails',True,2,3,
     'Apply the same fixed local letter permutation to two equal site rails plus a separate odd spare cycle. Fixed letters preserve copied maps. Correlated rails can create quiet paths and long runs, increasing S2; one spare transfer could keep b near baseline and delay E8. Prime eighty-three forces an explicit spare convention, so the idea is less cheap.',
     'TI has separate time-interleaved decks; this is one deck with diagonal paired site actions, not multiple reader banks.'),
    ('BC','FPGA placement engineer','Bit-reversed crossing',False,2,3,
     'A common bit-reversal and keyed local switches route eighty-three punctured sites. Fixed actions preserve passage maps; fast dispersion should lower S2 and E8, leave b dependent on class leakage, and probably shorten runs. Butterfly O1 and punctured shear O2 already capture this direction; no test is justified by another wiring order.',
     'Extension/near repeat of O1/O2; untested, no new negative coverage.'),
    ('PR','FPGA placement engineer','Periodic repair raster',False,2,2,
     'Restore a few sites to common-clock labels every eight ticks. A passage sees phase-dependent rather than fixed letter actions, endangering maps. Repair can lengthen runs and lower E8, but likely increases b and S2. PR/SR and WH8 already cover this pattern; reject without execution.',
     'Existing partial servo reset/WH8 overlap; explicitly not selected.'),
    ('ES','Island biogeographer','Unequal seasonal corridors',True,2,3,
     'Fixed letter actions use a common portal permutation connecting chambers of sizes seven, eleven, twenty-three, and forty-two. The chamber sizes are key-independent and actions stay fixed, keeping passage maps. Unequal escape times may broaden E8 and lengthen runs; small chambers may raise b and S2. This is a multiscale transport prior, not a changing source schedule.',
     'New unequal mesoscopic partition prior, conservative extension of PC and TC, not a separate broad cipher family.'),
    ('VR','Island biogeographer','Voter replacement',False,1,2,
     'A decoded class overwrites one state cell and a majority selects readers. The operation is not a fixed full-deck action, so copied maps need not survive. Forgetting may lower E8 and extend runs but also increases S2 and b. CR/MR/nilpotent reader histories overlap strongly; do not build.',
     'Existing replacement and majority families, no fresh mechanism credit.'),
    ('MP','Island biogeographer','Migration parity gates',True,2,3,
     'Constrain every fixed letter permutation to cross each chamber boundary an even number of times. Copied maps remain exact. Correlated crossings may leave long quiet reader paths and raise runs and S2; b may rise and E8 may remain early. No claim that even crossing implies reconvergence is made.',
     'TC Bernoulli cross swaps lack per-boundary parity coupling; no exact prior found.'),
    ('RF','Oral-formulaic epic editor','Literal refrain source',False,1,1,
     'Copy one source fragment into periodic tail positions. Fixed cipher actions still apply, but replacing planted copied passages can destroy their source isomorphs. It might increase S2 and runs, b is uncertain, and E8 can move either way. The fixed refrain screen already exists and is explicitly excluded here.',
     'Exact conceptual repeat of step186 refrain; rejected without execution.'),
    ('CO','Oral-formulaic epic editor','Consonant orbit agreement',True,2,3,
     'Constrain category actions to share a quotient permutation while retaining distinct noncommuting within-fibre actions. Fixed letters retain passage maps. A repeated category refrain can align quotient paths and lengthen runs without literal source edits, possibly reducing E8; reduced diversity may raise b and S2. No category inference from ciphertext is allowed.',
     'Unlike 107 banks, every letter has a distinct full action and no selected update bank. Quotient equality need not imply output equality; untested.'),
    ('HY','Oral-formulaic epic editor','Hyphen alternation latch',False,1,2,
     'Alternate two read frames at decoded punctuation. Copied passages retain a fixed map only for matching latch state. Latch alignment may extend runs and lower E8, while b and S2 can rise. Previous-category/frame families already cover the mechanism; semantic naming alone is not novelty.',
     'Extension of previous-letter and periodic frame banks; untested.'),
    ('RT','Board-game shuffling auditor','Reciprocal transcript ordering',True,3,3,
     'For each letter, choose a fixed multiset of sixteen swaps and order it so consecutive edges alternately touch and avoid the previous edge. Fixed action composition preserves passage maps. Alternating support growth may prolong quiet runs, raise S2, retain b and spread E8. Unlike an involution, the whole ordered product need not square to identity.',
     'New ordering prior; random transposition, single matching and block-swap menus lack alternating edge-intersection constraints.'),
    ('QA','Board-game shuffling auditor','Quenched action audit',False,2,2,
     'Choose a key only when its supplied plaintext produces one long run. Fixed actions would preserve maps, but score conditioning would manufacture the desired Lmax, S2 and E8 and distort b. This is a selection-bias diagnostic, not an admissible source/key law for the pilot; reject without draws.',
     'Rejected score-conditioned proposal, not experimental coverage or novelty credit.'),
    ]
    catalog=[]
    for i,(ident,persona,title,new,cheap,plaus,paragraph,overlap) in enumerate(data):
        catalog.append(dict(id=ident,persona=persona,title=title,scoped_new=new,cheapness=cheap,plausibility=plaus,product=cheap*plaus,paragraph=paragraph,overlap=overlap,order=i,selected=ident in ARMS,target='increase Lmax' if ident in ARMS else None))
    ranked=sorted(catalog,key=lambda x:(-x['product'],x['order']))
    assert [x['id'] for x in ranked[:3]]==ARMS
    save('CATALOG.json',dict(ideas=catalog,count=20,new_count=sum(x['scoped_new'] for x in catalog),personas=sorted({x['persona'] for x in catalog}),ranking=[x['id'] for x in ranked],selected=ARMS,frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),ranking_basis='subjective cheapness times plausibility before fresh cohorts; stable catalog-order ties; catalog file defined before encoder file, receipt finalized during preparation'))
    (OUT/'CATALOG.sha256').write_text(pin(OUT/'CATALOG.json')['sha256']+'\n')
    clock('Stage1 twenty ideas and three selected; checkpoint')
if __name__=='__main__':main()
