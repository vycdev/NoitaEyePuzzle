"""Receipt-only report, ledger and map closeout; no raw puzzle input or fitting."""
import json
from datetime import datetime,timezone
from pathlib import Path
from rg1146_admin import ROOT,OUT,dump,clock,START

NEXT='Run an unexposed executor against the complete exported model and source specifications to finish the clean-room audit.'


def read(name):return json.loads((OUT/(name+'.json')).read_text())


def run():
    now=clock('Stage5 report and ledger closeout')
    count=read('COUNT1146');enc=read('ENC1146');cores=read('CORES1146')
    pilot=read('POWER1146')['rows'];gate=read('OWNER_GATE1146')['rows'];eyes=read('EYE_VERDICTS1146')['rows']
    reservation=read('RESERVATIONS1146');replay=read('SEED_REPLAY1146');reencryption=read('REENCRYPTION1146')
    pby={x['design']:x for x in pilot};gby={x['design']:x for x in gate}
    components=[
      dict(component='counting',verdict='AGREES',detail='18 model records /39 historical count comparisons;1088 historical horizons exact;27200 reduced tuples;0 numerical disagreements.'),
      dict(component='encrypter',verdict='AGREES',detail='All68 historical committed planted ciphertext packets byte-identical /69836glyphs.'),
      dict(component='solver',verdict='PARTIAL',detail='102/102 complete reduced sets,34 proved faults and34 mutant acceptances agree;different forward SAT formulation. Untouched clean-room assurance unavailable because original domain solver was displayed.'),
      dict(component='gate',verdict='PARTIAL',detail='All11 eligible fresh gates complete;4pass. Original3 gated Marathon designs and chained host each2/4, so0/4 target gates replicate. New cases differ from old gates;no implementation disagreement inferred.'),
      dict(component='Eye verdicts',verdict='AGREES',detail='7/7 historical UNSAT statuses and first deaths reproduce. All17 paid designs UNSAT,4gated/13UNGATED,all68strictnullcallsUNSAT;1rawimport.'),
      dict(component='cores',verdict='AGREES',detail='30physical reset cores and5conditional chain cores agree.100reset and16conditional emission deletionsSAT. Expanded chain physical cores5/5/5/6/5 are deletion-minimal:26deletionsSAT.')]
    dump(OUT/'REDGATE1146.json',dict(overall='PARTIAL',components=components,numerical_disagreements=0,
         unresolved_scientific_disagreements=0,readable_Eye_text=False,
         completion='All authorized stages complete. Four target fresh gate failures prohibit their recovery routes; their permitted exact legality checks are labelled UNGATED. No time-limited research remainder.',
         next=NEXT))
    disclosures=[
      dict(issue='Clean-room source overrun',detail='While settling missing numeric specifications, requested lines1-152 displayed the entire139-line m96_1141_models.py, including the original inverse-domain solver. Untouched clean-room claim withdrawn; different forward SAT code and exhaustive controls remain auditable.'),
      dict(issue='Additional specification reads',detail='Exact bank/chart/phase formulas, missing source joins/traversal, delayed cut placement, and RNG call expressions were read as enumerated in SPEC_GAPS1146. No original counting, encrypter or solver function was executed.'),
      dict(issue='Initial filename inventory',detail='An initial rg --files inventory over results was broader than the later exact committed-metadata allowlist. It read filenames only, no private fixture, scratch tree or historical answer content.'),
      dict(issue='Temporary storage',detail='Initial null-detector compiler output was repository-local, but its inherited internal temporary directory was not forced or audited. Subsequent helper temp/cache environment is explicitly repository-local.'),
      dict(issue='Metadata adapters before fits',detail='COUNT1144 identifies hosts through label strings; two1144development key/source artifacts have no sealed ciphertext. Adapters stopped before scientific comparisons and were repaired;68existing planted packets all match.'),
      dict(issue='Postfreeze replay receipt adapter',detail='After all85Eye/null calls completed, tuple/list inequality stopped metadata replay. JSON normalization repairs the receipt;no consumer call repeated and no frozen file changed.'),
      dict(issue='Postfreeze core reference adapter',detail='1141embeds atoms but1144seals references to ignored core files. A hash-verifying reference resolver and finite physical checker were added;the frozen decoder/source/count files stayed unchanged. Source copies are now compactly committed in RESOLVED_CHAIN_CORES1146.'),
      dict(issue='Conditional core scope',detail='The original1144note explicitly states conditional emission minimality. Bare3/4emission sets areSAT;with the2distinct carry-source premises the physical cores are5/6cells and deletion-minimal. This agrees with the actual original scope, rather than correcting a physical-minimality claim it never made.')]
    dump(OUT/'DISCLOSURES1146.json',dict(rows=disclosures,scientific_outputs_retuned=False))
    lines=['# REDGATE — paid-wheel rebuild and admission audit, step 1146','',
      '**No readable Eye text appeared.** All17 exact Eye legality calls areUNSAT; the seven historical first deaths agree. Overall **PARTIAL**: numerical checks agree, but the clean-room source overrun prevents an untouched-review claim, and the four original target designs each fail the new recovery gate at2/4.','',
      f'Start **2026-11-06T21:14:52Z**; research, core checks and synthetic replay finished by **2026-11-06T21:56:14.879982Z**, at2,482.880 conservative elapsed/awake seconds. This report checkpoint is at{now["awake_upper_bound_seconds"]:.3f}seconds, within the12,600second cap. Stage4 ran from21:47:22 to21:55:59UTC, under its30minute cap. Every principal stage and both synthetic input/output seals were committed and pushed. One numerical worker; scientific children were serial,bounded and reaped. No subagents.','',
      '## Component verdicts','',
      '|Component|Verdict|Evidence|','|---|---|---|']
    lines += [f'|{x["component"]}|{x["verdict"]}|{x["detail"]}|' for x in components]
    lines += ['', 'There are **zero numerical or unsettled scientific DISAGREE rows**. The failed fresh gates use different books/seeds and do not regrade the old3/4gates. No solver wall, missing-implementation blocker, capped scientific call, Eye SAT lead or new Tier2promotion remains.','',
      '## Specification, counting and mechanics','',
      'SPEC1146 exports all numeric banks,83site body charts,periods49..64 and four explicit phase recipes. Before49,phase=t and the chart is identity. Later,(q,r)=divmod(t-ALIGN[b],P);the four modes are r,(r+q)%P,mirroredr on oddq,and(r+q(q+1)/2)%P. Each initial dial is independently paid and used. The chained host adds the previous complete body’s last retained ciphertext glyph after the chart at localt>=49;it adds zero paid bits. Originalc0is dropped and unused.','',
      'COUNT1146 independently computes N=83^P,312.376932–408.002524mechanical bits,zero naming bits,and singleton all-text aliases. Each fixed key and decoded past admits exactly27next emissions,so linearity givesN(27/83)^k without assuming independent keys. The reader-exchange host hasN=6806,zero mechanical and12.732591naming bits,and failsE49. All16Marathon count records and the two host records agree with39old comparisons. Decimal arithmetic preservesE1027without floating-point underflow. A separate finite census enumerates27,200key/text tuples.','',
      'The new decoder is one-hot Boolean SAT: each observed glyph contributes a positive clause of wheel values obtained from literal forward emissions. The solver has no language,source-window or naming-prior pruning and returns the lexicographically smallest complete key. Independent physical key/source enumeration agrees on102reduced packets;34proved faults reject,and the disabled repeated-observation mutant accepts all34. Sparse operational controls add6packets/4,704tuples,and the finite carry-end elimination checker agrees with operationalZ3on6reduced packets plus2proved faults.','',
      'All **68 available committed historical plant packets /69,836glyphs** re-encrypt byte-identically using both rebuilt modular and literal wheel encoders. This includes all60Marathon development/pilot/gate packets and all8chained pilot/gate packets. The two additional1144development source/key files do not seal a ciphertext,so they earn no historical byte-comparison credit.','',
      '## Frozen fresh trials and Eye calls','',
      'The 34pilot plants are allSAT and34strict nulls allUNSAT:11FULL_POWERED,6EXCLUSION_POWERED,0WALL. Eleven fresh gates then use the fixed seeds1146400000–3and1146450000–3. Four pass;all44gate nulls areUNSAT. Each successful selected text has at least1007/1027correct characters and every residual is certified by legal-key literal re-encryption of both planted and returned texts. Unique plaintexts require exact recovery. No key,book,window or output was redrawn for recovery.','',
      'FREEZE1146 reached origin before the one raw Eye import;raw and933framed checksums match. All17parent calls and68new strict Eye-parent null calls areUNSAT. The four new gate passes authorize their sole independent recovery calls;the remaining13routes,including all four original targets,are explicitlyUNGATED exact legality. Earlier235/234/233cell horizons are exceeded only as the newly frozen1027cell legality schedule;their first deaths still reproduce.','',
      '|Design|Pilot|Fresh gate correct /1027|Gate|Eye route / first death|64-string iid band|4 strict Eye-null deaths|Old death agrees|',
      '|---|---|---|---|---|---|---|---|']
    for eye in eyes:
        name=eye['design'];g=gby.get(name)
        correct=', '.join(str(v.get('correct','UNKNOWN')) for v in g['plants']) if g else 'Not eligible'
        gstatus=(g['verdict']+' '+str(g['successes'])+'/4') if g else 'NOT_RUN'
        route='GATED' if eye['route']=='GATED_DECODE' else 'UNGATED'
        nulls=', '.join(str(v['first_death']) for v in eye['results'][1:])
        old='Yes' if eye['agrees_with_historical'] is True else 'Not previously run'
        lines.append(f'|{name}|{pby[name]["verdict"]}|{correct}|{gstatus}|{route} UNSAT /{eye["results"][0]["first_death"]}|{eye["random_band"][0]}–{eye["random_band"][1]}|{nulls}|{old}|')
    lines += ['', 'Each full-horizon iid rate is0/64. Fresh actual-nine-body random bands use64paired strings across17designs,1,088calls;their extrema are not confidence intervals. A separate exact historical replay matches all1,024single-stream1141horizons plus64actual-framing chained horizons. Strict parent nulls preserve forks,first49mask,histograms,no doubles,and all detected copy spans/borders,but are correlated and supply no independent false-positive calibration. Longer-than-iid Eye survival is not readable text or a cipher signal. No legal output exists to score throughA27v3.','',
      '## Certificates and preservation','',
      'The30Marathon physical cores areUNSAT under all83literal wheel offsets,and all100one-cell deletions have full legal witnesses. The5chained certificates explicitly make conditional emission-minimality claims:their3/3/3/4/3emissions reject every wheel and all16conditional deletions admit a wheel. Their2distinct carry-source premises yield physical cores of **5/5/5/6/5cells**,each deletion-minimal with26full-key literal witnesses. Omitting those premises makes each bare emission setSAT,consistent with the original note’s stated scope. No hidden fixed primer is retained during physical deletion checks. Eight historical parent-null seeds were regenerated to check certificate origins;the four new Eye-null seeds were replayed insideStage4.','',
      f'Freshness reads{len(reservation["records"])}exact committed metadata records,including running-lane committed reservations and explicitused_ids. Direct namespace coverage is{len(reservation["covered_steps"])}/142;missing namespaces are{reservation["missing_steps"]}. Aggregated earlier used/reserved IDs are parsed conservatively;unavailable/uncommitted reservations are not assured. The six public English prose books arePG74413,74416,74417,74418,74419and74422;first2pilot,last4gate. Their raw/normalized hashes are disjoint from accessible prior hashes. Books and gate seeds are paired across designs,not independent cohorts.','',
      '**Clean-room limitation:** a missing-formula source read overran into the original139line domain solver. The rebuild therefore does not constitute an untouched clean-room review. SPEC_GAPS1146 lists the exact original-code reads,including legitimate missing source/cut/RNG details. Complete exported numeric and source specifications now support a future review without those original files. No original counting,encrypter or solver function was executed.','',
      'DISCLOSURES1146 also records the overly broad initial filename-only results inventory,the initial compiler temporary-directory uncertainty,and two postfreeze reporting adapters. The latter normalize JSON container types and resolve hashed core references;all frozen decoder,source,count and helper files remain byte-identical,and no Eye consumer call repeats. No private fixture,scratch content,historical Eye answer,game,login,global installation,other-process intervention,system/power setting,event log,contact or external research post was accessed. Network actions were public book retrieval and authorized Git delivery.','',
      f'Seed replay rebuilds all **{replay["plants"]}fresh plants and{replay["strict_nulls"]}strict synthetic nulls**. Literal verification checks **{reencryption["key_records"]}planted/selected keys over{reencryption["characters"]:,}characters**,in addition to the68historical packets. All original pins remain unchanged. Bulk stays under ignoredgenerated/rg1146with a SHA256/size manifest. The1138handoff was folded;1139rows already existed. Running1143/1145pending files remain untouched. New unprotected pending handoffs arriving during closeout are folded separately.','',
      'Compact receipts: [component verdicts](../results/redgate_1146_20261106/REDGATE1146.json),[counts](../results/redgate_1146_20261106/COUNT1146.json),[encrypter](../results/redgate_1146_20261106/ENC1146.json),[gates](../results/redgate_1146_20261106/OWNER_GATE1146.json),[Eye verdicts](../results/redgate_1146_20261106/EYE_VERDICTS1146.json),[cores](../results/redgate_1146_20261106/CORES1146.json),[disclosures](../results/redgate_1146_20261106/DISCLOSURES1146.json),[manifest](../results/redgate_1146_20261106/GENERATED_MANIFEST1146.json).','',
      'NEXT: '+NEXT,'']
    import re
    def readable(line):
        protected=r'(\[[^\]]*\]\([^)]*\)|`[^`]*`|\b\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z\b|(?:results|scripts|generated|notes|data)/\S+|\b\w+\.(?:py|cpp|json|md|jsonl|dylib)\b|\b\d+(?:\.\d+)?e[+-]?\d+\b|\b[A-Z][A-Z0-9_]*\d[A-Z0-9_]*\b)'
        parts=re.split(protected,line)
        for i in range(0,len(parts),2):
            value=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[A-Za-z])|(?<=[a-z])(?=[A-Z])',' ',parts[i])
            for old,new in [('SATeach','SAT each'),('UNSATeach','UNSAT each'),('strictnull','strict null'),
                            ('olddeathsagree','old deaths agree'),('full-key','full key'),('A27 v 3','A27 v3'),
                            ('clean-roomassurance','clean-room assurance'),('readableEye','readable Eye')]:
                value=value.replace(old,new)
            parts[i]=value
        return ''.join(parts)
    text='\n'.join(readable(line) for line in lines)
    (ROOT/'notes/REDGATE_20261106.md').write_text(text)
    ledger=ROOT/'notes/IDEAS.md';body=ledger.read_text()
    if body.startswith('## November 6, 2026 — REDGATE'):
        end=body.index('\n## ',3);body=body[end+1:]
    summary=('## November 6, 2026 — REDGATE step 1146\n\n'
      'We rebuilt the counting and wheel-puzzle programs and reproduced every earlier planted ciphertext with a committed packet. '
      'The new search matched exhaustive small puzzles, but the four previously gated designs each passed only two of the four new recovery cases. '
      'Every tested Eye design rejected the complete message packet, and no readable Eye text appeared. '
      'All earlier certificates passed within their stated scope, including the extra carry observations needed by the chained design. '
      'A disclosed read of the earlier solver limits the clean-room claim, so the next task is an unexposed review from the complete exported specifications.\n\n')
    body=summary+body
    if '<!-- BEGIN_STEP1146 -->' not in body:
        body+='\n<!-- BEGIN_STEP1146 -->\n## REDGATE step 1146 — rebuild, fresh gates and exact legality\n\n|Tier|ID|Hypothesis and test|Result and scope|\n|---|---|---|---|\n'
        ledgerrows=[
          ('COUNT','Paid key count, exact reach and alias classes reproduce the admission rule.','AGREES:18records,39comparisons,1088historicalhorizons,27200finite tuples;0numericaldisagreements.'),
          ('ENC','A rebuilt forward wheel reproduces every committed plant ciphertext.','AGREES:68packets/69836glyphs byte-identical;no original runtime invoked.'),
          ('SAT','Forward Boolean clauses preserve every reduced legal puzzle key/text.','102complete sets agree;34proved faults reject;34mutants accept. Clean-roomassurancePARTIAL due disclosed solver exposure.'),
          ('POWER','Fresh hidden paid keys are recoverable and strict nulls reject.','11FULL_POWERED/6EXCLUSION_POWERED/0WALL;34plantsSAT,34nullsUNSAT.'),
          ('GATE','Fresh frozen owner gates replicate recovery accuracy.','4/11gatespass;original3Marathon targets pluschain each2/4FAIL. All44strictnullsUNSAT;no redraw.'),
          ('EYE','One frozen call per paid design decides exact full-packet legality.','NOTHING readable:17UNSAT/68strictnullUNSAT;4gated,13UNGATED;7olddeathsagree,firstdeaths132–181;0/64iidSATeach.'),
          ('CORE','Every historical sparse certificate rejects and has valid deletion witnesses.','35/35scopeagreements;100reset+16conditionaldeletionsSAT;expandedchain5/5/5/6/5cells,26physicaldeletionsSAT.'),
          ('REPLAY','Fresh seeds, returned keys and original pins reproduce.','78plants+78nullsreplay;156literalkeys/160212characters;historical68packetsseparate;originalpinsunchanged.')]
        for ident,hyp,result in ledgerrows:body+=f'|1|1146-{ident}|{hyp}|{result} [Report](REDGATE_20261106.md).|\n'
        body+='\nNEXT: '+NEXT+'\n<!-- END_STEP1146 -->\n'
    folded=[]
    for path in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        if path.name in ('step1143_IDEAS_ROWS.md','step1145_IDEAS_ROWS.md'):continue
        marker='<!-- FOLDED_'+path.stem+' -->'
        if marker not in body:body+='\n'+marker+'\n'+path.read_text()+'\n';folded.append(str(path.relative_to(ROOT)))
        path.unlink()
    ledger.write_text(body)
    dump(OUT/'LEDGER1146.json',dict(folded_at_closeout=folded,earlier_folded=['notes/pending/step1138_IDEAS_ROWS.md'],
         already_present=['1139'],protected_pending_untouched=['1143','1145'],daily_summary_sentences=5))
    mapping=ROOT/'data/research-map.json';data=json.loads(mapping.read_text())
    node=dict(id='redgate-paid-wheel-rebuild-1146',parent='stateful',kind='test',status='inconclusive',
      title='Paid-wheel rebuild: exact legality agrees, fresh recovery gates mixed',
      entryCondition='Fixed sixteen Marathon96 banks/phase recipes and delayed ciphertext-last49-dial host;fresh synthetic gates before actual-input recovery.',
      description='Separate forward-emission Boolean SAT implementation and literal wheel replay audit the complete declared paid key spaces. Original solver exposure limits clean-room independence.',
      rule='E49>=1 and Eclasses1027<=1e-6 admits counting only;fresh98percent plus legal equivalence gate still governs recovery. Ungated exact legality never receives recovery credit.',
      observed='39/39count comparisons,68historical planted packets,102complete reduced sets and1088historical horizons agree.11full-powered designs yield4/11fresh gate passes;the original four targets each2/4.17Eye calls and68strict nullsUNSAT;7historicaldeathsagree.35core scopes checked,including5/6physical-cell chain cores.',
      limits='OverallPARTIAL:clean-room source read exposed the old domain solver;fresh original-target recovery gates fail. No numerical disagreement or readable text. The chained3/4emission cores are conditional on2carry-source glyphs,as the original note explicitly states. Only the exact named models are excluded.',
      next=NEXT,revisitWhen='An unexposed implementation audit, changed frozen model, fresh recovery method or independently verified counterexample changes the stated scope.',
      evidence=[dict(label=label,path=path) for label,path in [
        ('Full audit and limits','notes/REDGATE_20261106.md'),('Component verdicts','results/redgate_1146_20261106/REDGATE1146.json'),
        ('Fresh gates','results/redgate_1146_20261106/OWNER_GATE1146.json'),('Eye verdicts','results/redgate_1146_20261106/EYE_VERDICTS1146.json'),
        ('Conditional and physical cores','results/redgate_1146_20261106/CORES1146.json'),('Source exposure and other disclosures','results/redgate_1146_20261106/DISCLOSURES1146.json')]])
    existing=next((n for n in data['nodes'] if n['id']==node['id']),None)
    if existing is not None:existing.update(node)
    else:data['nodes'].append(node)
    mapping.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print('REPORT/LEDGER/MAP ready; folded',folded,flush=True)


if __name__=='__main__':run()
