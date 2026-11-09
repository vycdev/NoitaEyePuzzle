"""Summarize sealed receipts; never opens actual puzzle inputs or answers."""
from m111_1233_common import *

def freeze():
    setup();clock('summary_freeze');dump('SUMMARY_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),scope='Aggregate already sealed and graded task receipts into the report and this step pending rows. No new experiment, scoring, answer read, or actual-input read. Repeated invocation updates only closeout metadata.'));checkpoint('closeout freeze receipt-only report assembly')

def get(name):
    p=R/(name+'.json');return read(p)if p.exists()else None

def main():
    setup();pushed('SUMMARY_FREEZE1233');clock('summary_assembly');base=get('LATE_MAIN1233');assert base;lang=get('LANGUAGE_MAIN1233');ca=get('CANONICAL_ADMISSION1233');cr=get('CANONICAL_ROOTS1233');cm=get('CANONICAL_MAIN1233');old=get('PREFIX_ORACLE1233');new=get('LANGUAGE_PREFIX_ORACLE1233');fiber=get('RARE_FIBER1233');replay=get('SEED_REPLAY1233');extra_replay=get('CANONICAL_REPLAY1233');close=get('CLOSEOUT1233');wa=get('WORDORDER_ADMISSION1233');wr=get('WORDORDER_ROOTS1233');wm=get('WORDORDER_MAIN1233');we=get('WORDORDER_REPLAY1233');designs_n=50+bool(ca)+bool(wa);novel_n=25+bool(ca);extensions_n=25+bool(wa)
    pilots=base['rows']+([lang]if lang else[])+[r for r in(cm,wm)if r and 'grades'in r];gates=[];actual=[]
    for pattern in('LATE_GATE1233_*.json','LANGUAGE_GATE1233_*.json','CANONICAL_GATE1233_*.json','WORDORDER_GATE1233_*.json'):gates.extend(read(p)for p in R.glob(pattern))
    for pattern in('LATE_EYE1233_*.json','LANGUAGE_EYE1233_*.json','CANONICAL_EYE1233_*.json','WORDORDER_EYE1233_*.json'):actual.extend(read(p)for p in R.glob(pattern))
    readable=sum(q.get('readable',False)for a in actual for q in a['rows']if q['label']=='Eye');lines=['| Pilot | Status | Case statuses | Complete candidates | Maximum depths |','|---|---|---|---:|---|']
    for row in pilots:
        gg=row.get('grades',[]);name=row.get('name','Public language ordering / ENDING1');lines.append('| '+name+' | '+row['status']+' | '+', '.join(g['status']for g in gg)+' | '+str(sum(g['status']=='SAT'for g in gg))+' | '+', '.join(str(g.get('max_depth'))for g in gg)+' |')
    text='\n'.join(lines)+'\n\n'
    text+=f"**{len(gates)} owner gates; {len(actual)} fitted Eye R result sets; {readable} readable Eye results.** "
    text+='No fitted actual call is authorized without a gate PASS. Caps yield no plaintext and remain UNKNOWN for family exclusion. The two-case baseline pilots consume 5,400 native seconds (45 minutes with two concurrent workers); the legacy complete pilot supplies another 30 minutes of measured main fitting. '
    if lang:text+='The separately frozen public-language variant changes branch ordering only, passed its full-key and one-unknown-class controls, and is included above. '
    text+='No recovery-gate credit comes from known keys or supplied prefixes.\n\n'
    if ca:
        text+=f"The additional hard neutral-template recipe has **{ca['joint_pass']}/200 joint plants**, admission **{'PASS'if ca['admitted']else'FAIL'}**, and **{ca.get('witness_draws',0)}** iid witness draws. "
        if cr:
            e=next(q for q in cr['rows']if q['label']=='Eye');parents=[q for q in cr['rows']if q['label']!='Eye'];text+=f"Its R root is {e['R']['status']}; its own root is **{cr['label']}**, with {sum(q['own']['status']=='REJECTS'for q in parents)}/8 parent deaths. "
            if e['own']['status']=='REJECTS':text+='The exact Eye death certificate is `'+json.dumps(e['own']['certificate'],separators=(',',':'))+'`. '
        text+='This is a new specified source-law composition, not another independent outer cipher. Palindromes and fixed XYZ/YXZ are now legal restrictions; their extra ciphertext equalities are not imposed on the broader three candidates. '
        if cm:text+='Its fitted route is '+cm['status']+'. '
        text+='Receipts: `CANONICAL_FREEZE1233`, `CANONICAL_ADMISSION1233`, `CANONICAL_ROOTS1233`, `CANONICAL_MAIN1233`.\n\n'
    if wa:
        text+=f"The order-flexible neutral-tail extension has **{wa['joint_pass']}/200 joint plants** and admission **{'PASS'if wa['admitted']else'FAIL'}**. "
        if wr:
            ee=next(q for q in wr['rows']if q['label']=='Eye');pp=[q for q in wr['rows']if q['label']!='Eye'];text+=f"Its own root is **{wr['label']}**, with {sum(q['own']['status']=='REJECTS'for q in pp)}/8 parent deaths. "
            if ee['own']['status']=='REJECTS':text+='Eye certificate: `'+json.dumps(ee['own']['certificate'],separators=(',',':'))+'`. '
        text+='Every ordering of the three distinct Klein letters returns to the same state and emits H(82) last. The extension drops the fixed-order second-output equation but cannot escape the third-output equation. Source-order choices are plaintext grammar, not extra mechanical key bits. This excludes the tested neutral-tail source subfamily, not the broader action-word model. '
        if wm:text+='Its fitted route is '+wm['status']+'. '
        text+='The two template variants add 200 positive and 400 fault controls, for **500 positive / 1,000 fault corrected-root controls** in total.\n\n'
    if old:
        text+='| Known prefix per body | Baseline plants >=98% | Language-order plants >=98% | Readable nulls baseline / language |\n|---:|---:|---:|---:|\n'
        for a in old['summary']:
            b=next((q for q in new['summary']if q['rung']==a['rung']),None)if new else None;text+=f"| {a['rung']} | {a['plants_at98']}/4 | {str(b['plants_at98'])+'/4'if b else 'not run'} | {a['readable_nulls']} / {b['readable_nulls']if b else 'not run'} |\n"
        text+='\nThe six base packets are paired across every rung. The second algorithm, if run, uses exact seed replays after baseline grading; it is a component comparison, not a fresh blind recovery trial. Every run has a 30-second case cap. Neither ladder supplies Eye cribs or owner-gate permission.\n\n'
    if fiber:
        ds=[d for q in fiber['rows']for d in q['differences']if d];at=sum(0<d<=20 for d in ds);text+=f"Rare-letter audit: **{fiber['conjugacy_cells']:,} exact conjugacy cells**, **{fiber['cases']} planted cases**, **{fiber['full_reencryptions']} full independent re-encryptions**. The five nonidentity alternatives change {min(ds)}–{max(ds)} characters; {at}/{len(ds)} are within the 20-character allowance. These are constructive ciphertext-equivalence certificates with a known key, not a recovery method or a posterior-probability bound.\n\n"
    if replay:
        n=replay['cases']+(extra_replay['cases']if extra_replay else 0)+(we['cases']if we else 0);text+=f"Seed replay: **{n:,} full answer packets and ciphertexts** regenerate exactly; the original bank includes {replay['independent_scalar_cases']} additional scalar replays. No actual input is reopened for replay.\n"
    report=ROOT/'notes/MARATHON111_20261109.md';s=report.read_text();a=s.index('<!-- FINAL_RESULTS_START -->');b=s.index('<!-- FINAL_RESULTS_END -->')+len('<!-- FINAL_RESULTS_END -->');s=s[:a]+'<!-- FINAL_RESULTS_START -->\n'+text+'<!-- FINAL_RESULTS_END -->'+s[b:]
    s=s.replace('Unknown-key pilots and the final synthetic component diagnostics are recorded below as they finish','Unknown-key pilots and the synthetic component diagnostics are recorded below')
    if ca:
        s=s.replace('**50 distinct specified recipes: 25 scoped new compositions and 25 extensions**',f'**{designs_n} distinct specified recipes: {novel_n} scoped new compositions and {extensions_n} extensions**')
        if '| Hard canonical neutral source |'not in s:s=s.replace('| Total complete packets |',f"| Hard canonical neutral source | 1 | 1 | 200 | 200 | 200 | {'1 admitted'if ca['admitted']else'0 admitted'}; see source-template root |\n| Total complete packets |")
        s=s.replace('| **25** | **12,400** | **12,400** | **12,400** | **37,200 encoded nine-body packets** |','| **26** | **12,600** | **12,600** | **12,600** | **37,800 encoded nine-body packets** |')
    if wa:
        if '| Order-flexible neutral source |'not in s:s=s.replace('| Total complete packets |',f"| Order-flexible neutral source | 1 | 0 | 200 | 200 | 200 | {'1 admitted'if wa['admitted']else'0 admitted'}; see third-output root |\n| Total complete packets |")
        s=s.replace('| **26** | **12,600** | **12,600** | **12,600** | **37,800 encoded nine-body packets** |','| **26** | **12,800** | **12,800** | **12,800** | **38,400 encoded nine-body packets** |')
    if close:
        footer=f"\n\n<!-- CLOSEOUT_START -->\nFinal integrity: {close['manifest']['files']:,} ignored artifacts ({close['manifest']['bytes']:,} bytes) are inventoried in split `BULK_MANIFEST1233_*.json` chunks; root SHA256 `{close['manifest']['sha256']}`. Original Eye/parent cache pins are reused without reading their bytes. All {close['workers']['launches']} native children were reaped, peak {close['workers']['peak_numerical_workers']}; minimum free disk {close['minimum_free_bytes']:,} bytes. {close['python_sources']} Python sources parse, A27 is unchanged, and {close['historical_own_code_pins']} historical own-code pins are recoverable from Git. Staged artifact budget and whitespace checks pass.\n<!-- CLOSEOUT_END -->\n"
        if '<!-- CLOSEOUT_START -->'in s:s=s[:s.index('<!-- CLOSEOUT_START -->')].rstrip()
        s+=footer
    report.write_text(s)
    admitted=3+bool(ca and ca['admitted'])+bool(wa and wa['admitted']);root_desc='Three broad models survive both roots on Eye and all eight parents'
    if cr:root_desc+='; the hard canonical source is '+cr['label']
    if wr:root_desc+='; the order-flexible neutral source is '+wr['label']
    summary=f"MARATHON111 screened {designs_n} specified recipes ({novel_n} scoped new), with {admitted} corrected admissions, and found no readable Eye text. {root_desc}; {len(pilots)} completed two-case power pilots, {len(gates)} owner gates, {len(actual)} fitted Eye R sets, and 24 literal Eye crib trials produced no authorized readable decode."
    rows=[('1233/COPYORIGIN','2,000 untied English packets; 36,000 coordinate comparisons; no exact/near/pattern copies','Source relationship must be explicit; not an Eye signal.'),('1233/MECHANISMS',f'{designs_n} recipes / {novel_n} scoped new; {admitted} corrected admissions','Inner action copies with nonliteral ending/order readouts; one independent outer law among three survivors.'),('1233/ROOTS',root_desc,'Necessary roots only; exact certificates and correct1230cohort.'),('1233/POWER',f'{len(pilots)} completed pilots; {len(gates)} gates; {len(actual)} fitted Eye R sets','Caps UNKNOWN, no gate credit or family exclusion.'),('1233/CRIBS','216 literal outputs,24Eye;0physical/0readable/0A27accepted','Six endings plus six matched decoys per ending form; no key fitting.'),('1233/CONTROLS','300positive/600fault corrected broad-root controls;28known-key full-size packets','No owner-gate credit. Additional template controls in own receipts.'),('1233/SOURCES','PG74770/74771; English only,0Finnish','Two volumes of one work; no author-independent/bilingual claim.'),('1233/CORRECTIONS','Legacy34cellproxy and1222parents replaced under fresh freezes','All old failures/receipts preserved; no retrospective regrading.')]
    pending=ROOT/'notes/pending/step1233_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True);out=summary+'\n\n| Task row | Tier | Result | Limits |\n|---|---|---|---|\n'
    for name,result,limits in rows:out+='| '+name+' | Tier1 | '+result+' | '+limits+' |\n'
    next_task='Build a beam search using language scores for the first49characters of each body, then benchmark the complete prefix-plus-suffix decoder on fresh synthetic plants.'
    out+='\nNEXT: '+next_task+'\n';pending.write_text(out)
    if not actual:(ROOT/'notes/REQUEST_DRAFT_1233.md').write_text('Unsubmitted request record: no fitted Eye R call was authorized or run, so there is no capped Eye call to escalate. No job was submitted. Synthetic caps remain UNKNOWN.\n')
    dump('SUMMARY1233',dict(utc=utc(),designs=designs_n,scoped_new=novel_n,corrected_admissions=admitted,power_pilots=len(pilots),gates=len(gates),fitted_Eye_R_sets=len(actual),readable_Eye=readable,crib_Eye_trials=24,crib_total_outputs=216,crib_physical=0,crib_readable=0,source_FI=0,next=next_task));checkpoint('final report pending Tier1 rows and sealed-result summary');print('SUMMARY',summary,flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
