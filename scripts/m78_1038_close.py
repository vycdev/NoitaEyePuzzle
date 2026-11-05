"""Lane1 ledger upkeep and a concise, bounded Marathon78 record."""
from m78_1038_common import *
NEXT='Build and validate the two-state word-initial CASESTENCIL opening counter on fresh synthetic parents before any frozen Eye census.'
def readable_prose(text):
    targets={}
    def hold(m):
        token='ZZLINK'+chr(65+len(targets))+'ZZ';targets[token]=m.group(0);return token
    text=re.sub(r'\]\([^)]+\)',hold,text)
    text=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',text)
    for a,b in [('v 3','v3'),('openingforks','opening forks'),('isomorphblocks','isomorph blocks'),('firstdivergence','first divergence'),('percentfree','percent free'),('wrongconfiguration','wrong configuration'),('nativecalls','native calls'),('rootchecks','root checks'),('nativeinputfiles','native input files'),('source/key','source/key'),('deadEye','dead Eye'),('deadnull','dead null'),('parentnulls','parent nulls'),('pendinghand-offs','pending handoffs'),('Tier1row','Tier 1 row'),('Tier 1 row','Tier 1 row'),('P1main','P1 main'),('lane3and','lane 3 and'),('rawA4','raw A4'),('scores16','scores 16'),('own-candidate','own-candidate'),('scores 16,16,15,15','scores 16, 16, 15, 15'),('versus 0.0025,8,946,288','versus 0.0025, 8,946,288'),('checks,zero','checks, zero'),('matchednulls','matched nulls'),('1 pending handoffs','one pending handoff')]:text=text.replace(a,b)
    for token,target in targets.items():text=text.replace(token,target)
    return text
def fold_pending(ledger):
    folds=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_bytes();rel=str(p.relative_to(ROOT));blob=subprocess.run(['git','rev-parse','HEAD:'+rel],cwd=ROOT,capture_output=True,text=True).stdout.strip()
        def link(m):
            label,target=m.groups()
            if '://'in target or target.startswith(('/', '#')):return m.group(0)
            path,sep,anchor=target.partition('#');dest=os.path.relpath((p.parent/path).resolve(),ROOT/'notes')
            return '['+label+']('+dest+('#'+anchor if sep else'')+')'
        adjusted=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,raw.decode())
        ledger+='\n\n## Folded completion handoff — '+p.stem+'\n\n'+adjusted.rstrip()+'\n'
        folds.append(dict(path=rel,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob=blob or None,source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),link_policy='Relative Markdown links rebased from notes/pending to notes; received status and limitations preserved.'))
        p.unlink()
    return ledger,folds
def fold_more():
    """Fold a handoff that arrived during final Git publication."""
    clock('close_late_handoff_before')
    lp=ROOT/'notes/IDEAS.md';ledger,added=fold_pending(lp.read_text());assert added
    lp.write_text(ledger);receipt=read(R/'LEDGER_FOLD1038.json');receipt['folded']+=added;receipt['count']=len(receipt['folded']);receipt['late_close_utc']=dt.datetime.now(dt.timezone.utc).isoformat();receipt['origin_head']=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip();write(R/'LEDGER_FOLD1038.json',receipt)
    data=read(ROOT/'data/research-map.json');node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib');brief=[];links=[]
    for f in added:
        text=subprocess.check_output(['git','cat-file','blob',f['git_blob']],cwd=ROOT).decode()
        summary=next((p.replace('\n',' ').strip()for p in text.split('\n\n')if p.strip()and not p.lstrip().startswith(('#','|'))),'')
        brief.append(summary);node['observed']+=' Folded '+f['path']+': '+summary
        for target in re.findall(r'(?:notes/)?[A-Z][A-Z0-9_]+_2026\d+\.md',text):
            path=target if target.startswith('notes/')else'notes/'+target
            if(ROOT/path).is_file()and path not in links:links.append(path)
    for path in links:
        if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(label='Folded lane completion '+Path(path).stem,path=path))
    node['limits']+=' Received1037verdictPARTIAL: dependent1035Eyeoutputs should be held pending replay resolution; its4/4fresh synthetic gate does not erase2/4historical replay.'
    data['history'].insert(0,dict(date='2026-11-05',summary='Step1038close folds late handoff: '+' '.join(brief)));write(ROOT/'data/research-map.json',data)
    p=ROOT/'README.md';s=p.read_text();extra=' '.join(brief)+' '+' '.join(f'[Related lane report]({v}).'for v in links)
    p.write_text(s.replace('\nNEXT:','\n'+extra+'\n\nNEXT:'))
    p=ROOT/'notes/MARATHON78_20261105.md';s=p.read_text();s=re.sub(r'Lane 1 folds \*\*[^*]+\*\*','Lane 1 folds **'+str(receipt['count'])+' pending handoffs**',s)
    extra='A second handoff arrived during the final push/rebase and was folded before completion. '+' '.join(brief)
    p.write_text(s.replace('\nAdministrative corrections:', '\n'+extra+'\n\nAdministrative corrections:'))
    clock('close_late_handoff_complete',added=len(added),total=receipt['count'])
def main():
    clock('close_report_before')
    c=read(R/'CENSUS1038.json');pilot=read(R/'PILOT1038.json');ctrl=read(R/'CONTROLS1038.json');rr=read(R/'RECOUNT1038.json');res=read(R/'RESERVATIONS1038.json');proposal=read(R/'PROPOSALS1038.json');pub=read(R/'PROTOCOL_PUBLICATION1038.json')
    assert c['status']=='COMPLETE'and rr['status']=='PASS'and read(R/'REGENERATION1038.json')['status']=='PASS'
    assert all(s['eye_surviving_entries']==s['null_surviving_entries']==s['unresolved']==0 for s in c['candidates'])
    assert read(R/'STAGE4_1038.json')['status']=='NOT_ADMITTED'
    ledgerpath=ROOT/'notes/IDEAS.md';ledger=ledgerpath.read_text();marker='<!-- BEGIN_STEP1038 -->';assert marker not in ledger
    ledger,folds=fold_pending(ledger)
    write(R/'LEDGER_FOLD1038.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),origin_head=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip(),count=len(folds),folded=folds,remaining_pending=0))
    daily='''<!-- BEGIN_DAILY_STEP1038 -->
## Daily summary — November 5, 2026, step 1038

We developed twelve explanations for why the guessed beginnings fail, using four occupations absent from earlier marathons.
We kept four explanations and checked their programs against small examples where every answer could be counted.
All four kept the correct choices on invented messages, although three also kept too many shuffled tests for further decoding.
Every one of the 1,534 guessed beginnings then failed under all four explanations, and every matched shuffled test failed too.
No readable puzzle text appeared, so no naming search or fresh recovery gate was allowed.
<!-- END_DAILY_STEP1038 -->
'''
    rows=[]
    for p in proposal['proposals']:
        if p['kept']:
            s=next(s for s in pilot['candidates']if s['model']==p['id']);low='; LOW_POWER'if s['LOW_POWER']else''
            result=f'NOTHING / LEGALITY_EMPTY: pilot true roots {s["true_roots"]}/4, median wrong-configuration kill {s["median_wrong_configuration_kill"]:.1f}, nulls {s["null_survivors"]}/16{low}. Eye 0/1534 and null 0/1534, exact paired p=1 versus p<0.0025, zero caps. No naming, gate or readable recovery.'
        else:result='UNTESTED / DEFERRED before build: lower cheapness times plausibility rank; zero new negative coverage.'
        rows.append('|2026-11-05 / Tier 1 / M78-'+p['id']+' / '+p['novelty']+'|'+p['persona']+': '+p['mechanism']+' Test: '+p['decode_or_crib_test']+'|'+result+' Nearest prior: '+p['nearest_prior']+'|')
    section='\n<!-- BEGIN_STEP1038 -->\n## Step 1038 — Marathon 78: four opening-wall explanations\n\n|Date/tier/ID|Assumption and concrete test|Result and limits|\n|---|---|---|\n'+'\n'.join(rows)+f'''\n
[Report](MARATHON78_20261105.md); [proposals](../results/marathon78_1038_20261105/PROPOSALS1038.json); [controls](../results/marathon78_1038_20261105/CONTROLS1038.json); [pilot](../results/marathon78_1038_20261105/PILOT1038.json); [counts](../results/marathon78_1038_20261105/CENSUS1038.json); [recount](../results/marathon78_1038_20261105/RECOUNT1038.json).

NEXT: {NEXT}
<!-- END_STEP1038 -->
'''
    ledgerpath.write_text(daily+section+'\n'+ledger)
    ptable='\n'.join(f'|{s["model"]}|{s["true_roots"]}/4|{s["median_wrong_configuration_kill"]:.1f}|{s["null_survivors"]}/16|{s["status"]}|{"yes"if s["LOW_POWER"]else"no"}|'for s in pilot['candidates'])
    ctable='\n'.join(f'|{s["candidate"]}|0/1534|0/1534|1/1|0.0025|0|'for s in c['candidates'])
    cat='\n'.join(f'|{p["id"]}|{p["persona"]}|{p["novelty"]}|{p["score"]}|{"kept"if p["kept"]else"deferred"}|'for p in proposal['proposals'])
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60
    report=f'''# Marathon 78 — the opening-death wall, step 1038, lane 1

No readable Eye or null text appeared. **All four frozen candidates are LEGALITY_EMPTY:** paired-contact transport PAIREJECT, letter-dependent folded routes GUSSET, adjacent-difference source recoding PAIRDIFF and cumulative-sum source recoding RUNSUM. Each rejects all 1,534 openings and matched nulls, with exact paired p=1 versus the frozen threshold p<0.0025. No naming pilot, fresh owner gate or fitted Eye decode is admitted.

Start **{START.isoformat()}**. Every elapsed UTC second is conservatively charged on the owner-declared never-sleep Mac; native caps use monotonic clocks. Report snapshot **{elapsed:.3f} charged machine minutes**, within 200 including 20 reserved for closeout and the 240-minute awake limit. CLOCK1038 records every stage boundary: pins/books 5.796 minutes, proposals 6.489, controls 9.684, pilot 10.024 and census 13.316. Final timing is in DELIVERY1038. One serial numerical worker/thread, no subagents or helper service. All task writes and temporary/cache/bulk data are repository-local; other clones are read only.

## Pins, books and proposal search

PINS1038 authenticates the 1033/1036 wrappers and physical root checkers, 1034 propagation-only mode, 1032 action builders, unchanged 1019 P1 binary, 1031 CL portfolio/build (read-only, unused), CENSUS_PROTOCOL1030 null law, 959 builder/framing, frozen A27 menu, 1011 certificate, 1023 grader and A27 v3 readability adapter. The compiled census uses only the unchanged P1 forced propagation: no naming branch, heuristic score or key output. Every entry visits 729 roots x,k,0,0. PAIRDIFF/RUNSUM use exact A4 tables; their whole prefixes are deterministically recoded before propagation, with inverse recoding specified for a conditional complete decode.

The committed-metadata freshness audit covers steps 1004 and 1006–1037 across 15 lane heads plus origin/main, including the pushed lane-2/lane-3 pins: **{res['files']} file/ref records, {res['unique_metadata']} unique metadata blobs, {res['explicit_id_fields']} explicit ID fields**. Step 1009 has no manifest; its absence is explicit. Protected aliases are excluded before content reading/hashing. Preferred PG56602/56603/56605/56608 retain their inherited unplanted gate reservations; no gate is generated and none is consumed. Exposed English PG56600/56601 supply four fixed source/key draws per kept candidate, alternating books; these are fresh synthetic draws on exposed books, not four independent fresh books.

PERSONA_SEARCH1038 searches IDEAS and every earlier notes/*MARATHON* file in full, with hashes, occupation queries and nearest proposal hits. The four unused occupations are **zip-fastener tooth-setting mechanic, sail loft pattern cutter, spectrograph slit-mask machinist and book-sewing frame setter**. A proposed braille role was caught as overlapping Marathon40 and replaced before freeze. These are reasoning perspectives of one executor. Twelve proposals contain **6 scoped NEW and 6 EXTENSION** entries; four are kept, **2 NEW**. NEW applies to an exact finite recipe absent from this local review; matching, folding, chart changes and arithmetic recoding have credited precedents. No worldwide novelty or independent-review claim is made.

|Proposal|Persona|Scope|Cheapness × plausibility|Decision|
|---|---|---|---:|---|
{cat}

PROPOSALS1038 states each complete mechanism, reason for early opening death, nearest prior, test, pilot, unchanged null and estimated price. Descending subjective cheapness × plausibility selects scores16,16,15,15. The proposal freeze is pushed as 785440385b74177478542bb91eb5ff0765baa93f before build/pilots and Eye access. The six-new and two-new-kept targets are met. No queued two-change A4 sweep, first20free menu, truncated CL or CL red-team task is started.

PAIREJECT replaces cyclic transport with 27 disjoint bank/contact swaps and 29 fixed sites. GUSSET folds each route at a letter/key-dependent cut before rotating it, preserving the ejection turn. PAIRDIFF feeds p[t]−p[t−1] modulo27 to ordinary A4; RUNSUM feeds the cumulative sum modulo27. Both reset their zero primer per body. A correct natural opening can therefore die immediately under the wrong transport, route or letter representation. These are testable explanations, not evidence that Noita uses them.

## Controls and planted pilots

All four candidates pass **48 complete reduced root-answer sets** against complete-key brute force and **16 full-size supplied-key truths /16,432 characters**. Fourteen brute-selected action-table faults and six recoding faults alter a complete answer set and are caught; every new action or recoding path has at least two. Fault selection enumerates all12frozen fixtures per fault, so its240extra brute calculations are sensitivity checks, not independent power cases. Wrong transport, wrong fold, inverse pull, omitted zero-letter action, shifted action indexing, wrong recurrence, wrong primer and missing body reset are covered. All five full-size tables, including baseline A4, match independently written forward-position geometry: **98,415 rows**. Normal source recoding and its inverse also match separate implementations.

The pushed PILOT_PROTOCOL fixes four source/key seeds per candidate and four null seeds per parent before generation. Plants use 1,027 characters from joined verbatim public-book windows, 151 supplied opening letters, all36forks, all83labels and no doubles. Eighteen copied **source** passages are imposed before recoding; the full Eye ciphertext mask or every source copy becoming an isomorph is not claimed. All detected ciphertext isomorphs are preserved by the unchanged1030null law. No fallback, redraw or weakened certificate is used.

The census receives no source key or true-root hint. It evaluates all729roots under the own configuration and the four fixed wrong configurations: the other three kept candidates plus rawA4. Every pilot output is sealed before answer-file grading. Input/answer files are separate, but this is procedural separation in one executor/shared filesystem, not OS-enforced blindness. PASS requires own root retention≥3/4 AND (median whole wrong-configuration kill≥0.8 OR null survival≤4/16). More than4/16null survivors additionally marks LOW_POWER and forbids Stage4.

|Candidate|True roots|Median wrong-configuration kill|Null survivors|Pilot|LOW_POWER|
|---|---:|---:|---:|---|---|
{ptable}

All four pass the declared OR rule through selectivity. Only PAIRDIFF avoids LOW_POWER. Independent physical root checks reproduce all80own-candidate pilot entries. These tests establish finite root-discrimination capability, not plaintext recovery or owner-gate credit.

## Frozen nulls-first Eye counts

One EYE_PROTOCOL per candidate is committed and pushed as **{pub['commit']}**, verified on origin/main before the first Eye payload operation. It pins each complete original/transformed menu, physical table, implementation, root domain, cap and comparison. The only unexamined prediction is whether this exact candidate retains opening roots more often than its matched nulls. Published all-nine framing, forks, isomorphs, the menu and prior opening deaths are disclosed; this is no held-out ninth-message test.

Exactly1,534Eye-parent nulls are constructed once and shared across candidates, with seeds **1038900000+4*j+i, i=0**. The pinned1030/959/947/759law preserves lengths, all83labels, body histograms, no doubles, all36openingforks, detected isomorphblocks/borders, fixed openings/firstdivergence and minimum30total/10percentfree changes. Every certificate is checked at construction and independently at close. These feasibility-conditioned nulls have no mixing guarantee. All candidate null counts are sealed before **any** candidate Eye count starts.

The sole SIGNAL rule is the one-sided exact paired discordance tail. For E Eye-only and N null-only surviving entries, p=Σ[k=E..E+N]C(E+N,k)/2^(E+N), with p=1 for no discordance. The Bonferroni threshold is0.01/4=**0.0025 (1/400)**. Overlapping menu entries and conditioned nulls are not independent population draws; this is a frozen menu diagnostic, not a cipher-family inference.

|Candidate|Eye entries alive|Null entries alive|Exact p|Threshold|Unresolved|
|---|---:|---:|---:|---:|---:|
{ctable}

All **12,272 entry evaluations /8,946,288 root checks** finish, with zero survivors, caps, language evaluations, naming branches or key outputs. Independently built physical tables and forward-position propagation recheck **20deadEye+20deadnull per candidate:160entries/116,640roots**, all agreeing. There are no survivors to recheck. LEGALITY_EMPTY settles only these151-letter menus, exact rules/recodings and729roots; it excludes neither another opening nor a broader model.

## Decode admission, replay and closeout

Stage4 is **NOT_ADMITTED: no Eye root survives**. The300secondP1 exposed naming pilot, fresh four-English owner gate/eight negatives and survivor-onlyEye run are all UNRUN. No reserved book is planted. REQUEST_DRAFT_1038 is unnecessary because no admitted decode is deferred. The owner98percent-plus-proven-equivalence rule remains unchanged. Readable supplied public-book controls are not recovered Eye text.

RECOUNT1038 authenticates **{rr['native_process_calls']}nativecalls/{rr['native_packets']:,}packets/{rr['root_checks']:,}rootchecks**, re-encrypts and inversely decodes all32synthetic supplied keys/**32,864characters**, independently recertifies64pilot+1,534Eye-parentnulls, and recomputes every exact p and null-first boundary. Native root work totals {rr['native_root_seconds']:.3f}seconds. REGENERATION1038 repeats the frozen seeds without any solver: all92nativeinputfiles,32source/key packets, normal/fault pull tables and1,598nulls reproduce exactly. Replay supplies no new power case. Bulk stays ignored, with hashes, sizes, seeds, dependencies and exact commands in GENERATED_MANIFEST1038.

Lane1 folds **{len(folds)}pendinghand-offs** present on origin/main at close into IDEAS, preserving statuses, limitations, links, hashes and Git blobs. IDEAS has one Tier1row per proposal and five full non-specialist daily sentences. The existing map node and short README are updated, with folded lane results linked when present. The research-map build/tests and staged artifact budget must pass before final commit/push. AGENTS gains no section and is unchanged.

Administrative corrections: the initial filename-only discovery exceeded the exact-path preference but opened/hashed no payload; later result reads use exact paths or a finite committed metadata allowlist with protected aliases excluded first. The first stage0attempt used the plural1013menu receipt as singular and stopped before reading any menu; it was corrected to the pinned1030receipt. The initial redirected log directory was absent and was created inside ignored storage. The inherited unused P1main emits a compile warning; the separate census entry point and all controls pass. No failed scientific output is regraded or substituted.

No private fixture, historical Eye answer, game/save/Steam/login, login-dependent download, external research post, contact, global install, other-process intervention, persistent setting or power/event-log operation occurs. Running lane2/lane3and protected job paths are not written. The only Eye payload use is the frozen Stage3counts and their deterministic verification. No new cipher SIGNAL or Tier2promotion is claimed.

NEXT: {NEXT}
'''
    finalfresh=read(R/'FRESHNESS1038.json')
    report=report.replace('## Controls and planted pilots',f'The final committed-book audit covers {finalfresh["files"]} file/ref records and {finalfresh["unique_metadata"]} unique metadata blobs, again finding no actual-use descriptor for the preferred four books. The unused CL portfolio binary and model are authenticated in SUPPLEMENTARY_PINS1038 at close; their source and dispatcher were pinned at stage0, and no late verification is credited as a pre-Eye control.\n\n## Controls and planted pilots')
    (ROOT/'notes/MARATHON78_20261105.md').write_text(readable_prose(report))
    data=read(ROOT/'data/research-map.json');node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib')
    addition=' Step1038 Marathon78: four unused occupations,12proposals/6scopedNEW,4kept/2NEW. All48complete tiny sets,20sensitivefaults and16fulltruths pass. All4pilots retain4/4trueroots,medianwrongconfigurationkill1;nullsurvival6/5/4/6of16 makes3LOW_POWER. PAIREJECT/GUSSET/PAIRDIFF/RUNSUM each Eye0/1534,null0/1534,p1 versus.0025,0caps;8,946,288censusroots. Independent160deadentry checks agree. No readable text,naming,gate or Eye fit.'
    node['observed']+=addition;node['limits']+=' Step1038 covers only these exact two motion laws/two source recodings,151lettermenus and729roots. Synthetic root-discrimination pilots are not plaintext-recovery evidence;3LOW_POWERarms cannot decode. Conditioned nulls/overlapping menus limit inference.';node['next']=NEXT
    for label,path in [('Marathon78 opening-wall tests','notes/MARATHON78_20261105.md'),('Step1038 proposal freeze','results/marathon78_1038_20261105/PROPOSALS1038.json'),('Step1038 counts','results/marathon78_1038_20261105/CENSUS1038.json'),('Step1038 recount','results/marathon78_1038_20261105/RECOUNT1038.json')]:node.setdefault('evidence',[]).append(dict(label=label,path=path))
    folded_links=[];folded_summaries=[]
    for f in folds:
        text=subprocess.check_output(['git','cat-file','blob',f['git_blob']],cwd=ROOT).decode()if f['git_blob']else''
        summary=next((p.replace('\n',' ').strip()for p in text.split('\n\n')if p.strip()and not p.lstrip().startswith(('#','|'))),'')
        if summary:folded_summaries.append(summary);node['observed']+=' Folded '+f['path']+': '+summary
        for target in re.findall(r'(?:notes/)?[A-Z][A-Z0-9_]+_2026\d+\.md',text):
            path=target if target.startswith('notes/')else'notes/'+target
            if(ROOT/path).is_file()and path not in folded_links:folded_links.append(path)
    for path in folded_links:
        if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(label='Folded lane completion '+Path(path).stem,path=path))
    data['history'].insert(0,dict(date='2026-11-05',summary=addition.strip()));data['updated']='2026-11-05';write(ROOT/'data/research-map.json',data)
    handoffs=' '.join(f'[Related lane report]({p}).'for p in folded_links)
    (ROOT/'README.md').write_text(readable_prose(f'''# Noita Eye Messages

**Marathon78: four opening-wall explanations each reject all1,534Eye openings and matchednulls. No readable text appeared.**

Twelve proposals include six scoped new ideas. Four pass planted root pilots, though three are low power against nulls. Paired-contact transport, folded routes, adjacent-difference recoding and cumulative-sum recoding all leave zero Eye or null survivors: exact p=1 each versus0.0025,8,946,288root checks,zero caps. Independent checks agree. No naming search or recovery gate is admitted; these results settle the frozen menus only.

Details: [report](notes/MARATHON78_20261105.md), [proposals](results/marathon78_1038_20261105/PROPOSALS1038.json), [pilot](results/marathon78_1038_20261105/PILOT1038.json), [counts](results/marathon78_1038_20261105/CENSUS1038.json), [ledger](notes/IDEAS.md), [research map](research-map.html). {' '.join(folded_summaries)} {handoffs}

NEXT: {NEXT}
'''))
    clock('close_report_complete',pending_folded=len(folds),proposal_rows=12)
if __name__=='__main__':fold_more()if len(sys.argv)>1 and sys.argv[1]=='fold-more'else main()
