"""Compact ANNEALSEED receipts and a plain-English side-lane handoff."""
from as1384_run import *
import csv,io

def finish():
 clock('finish_start');pool=read(R/'VOTE_POOLS.json')['cases'];s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json') if (R/'STAGE3.json').exists() else None
 endpoints=[]
 for la in ('en','fi'):
  endpoints += [row_grade(la,tag,z) for tag,z,_ in saved_outputs(la)]
  for seed in ([1384101,1384102,1384103] if la=='en' else [1384201,1384202,1384203]):
   endpoints.append(row_grade(la,str(seed),read(G/'outputs'/f'anneal_{la}_{seed}.json')))
 write(R/'ENDPOINTS.json',dict(rows=endpoints,credit='Projections unless an independent full physical certificate passes.'))
 buf=io.StringIO();writer=csv.writer(buf,delimiter='\t');writer.writerow(['language','supplied_rank','nonidentity_rank','letter','supplied_frequency','true_row_vote_rank','top_vote_exact','top_vote_count','distinct_votes','endpoint_exact_rows'])
 for la in ('en','fi'):
  f=frequency(packet(la))[1];order=sorted(range(27),key=lambda x:(-f[x],x));byid={z['id']:z for z in pool[la]['rows']}
  for rank,x in enumerate(order,1):
   z=byid[x];grades=[]
   for ep in endpoints:
    if ep['language']==la:grades.append(ep['tag']+':'+str(int(next(v['exact'] for v in ep['rows'] if v['id']==x))))
   writer.writerow([la,rank,z['nonidentity_rank'],z['letter'],f[x],z['true_row_vote_rank'] or 'absent',int(z['top_exact']),z['votes'][0]['count'],len(z['votes']),';'.join(grades)])
 (R/'ROW_VOTES.tsv').write_text(buf.getvalue())
 # Review samples contain output from the already-open synthetic cases only.
 projected={}
 for la,seeds in [('en',[1384101,1384102,1384103]),('fi',[1384201,1384202,1384203]),('null',[1384301])]:
  projected[la]=[[''.join(ABC[x] for x in row) for row in read(G/'outputs'/f'anneal_{la}_{seed}.json')['plaintext']] for seed in seeds]
 write(G/'outputs/REVIEW_PROJECTED.json',projected)
 summary={}
 for la in ('en','fi'):
  rows=pool[la]['rows'];ordered=[z for z in rows if z['nonidentity_rank'] is not None]
  selected=[ep for ep in endpoints if ep['language']==la and ep['tag'].isdigit()]
  summary[la]=dict(top4_vote_ranks={z['letter']:z['true_row_vote_rank'] for z in ordered[:4]},top8_vote_ranks={z['letter']:z['true_row_vote_rank'] for z in ordered[:8]},top4_top_vote_exact=sum(z['top_exact'] for z in ordered[:4]),top8_top_vote_exact=sum(z['top_exact'] for z in ordered[:8]),new_endpoints=[{k:ep[k] for k in ('tag','correct','rows_exact','top4_exact','top8_exact','certificate')} for ep in selected])
 calls=s2['calls'];v=[z for z in calls if z['tag'].startswith('V_')];h=[z for z in calls if z['tag'].startswith('H')]
 checkpoint('SUMMARY',cases=summary,V=v,H=h,stage3=s3,handoff_written=False,frozen_S_blocked=True,no_owner_gate_credit=True)
 def ranges(z):return '—' if z['best_correct'] is None else f"{z['worst_correct']}–{z['best_correct']}/1027"
 table=['|Call|Texts|Worst–best correct|Emissions|Nodes / failures|End|','|---|---:|---:|---:|---:|---|']
 for z in calls:
  emissions='—' if z['deepest_emissions']<0 else str(z['deepest_emissions'])
  table.append(f"|{z['tag']}|{z['distinct_texts']}|{ranges(z)}|{emissions}|{z['nodes']:,} / {z['failures']:,}|{z['status']}|")
 rank_lines=[]
 for la in ('en','fi'):
  c=summary[la];rank_lines.append(la.upper()+': '+', '.join(letter+' '+('absent' if rank is None else str(rank)) for letter,rank in c['top8_vote_ranks'].items())+'.')
 stage3text='Not run: task time limit.' if not s3 else '; '.join(z['language'].upper()+' '+z['letter']+': V '+str((z['V_subtree']['branch'] or {}).get('nodes','not entered'))+' nodes ('+('refuted' if z['V_subtree']['refuted'] else 'unresolved')+'); separate DFS '+str(z['nodes_below_wrong_seed'])+' nodes, '+z['status'] for z in s3['rows'])+'.'
 note=f'''# ANNEALSEED — step 1384, November 17, 2026

**No 98% recovery was established; V and all eight H calls returned zero certificates.** No new readable message appeared beyond known-key checks and supplied fragments. The requested frozen S-ranked comparison remains **incomplete: its order-5 tables are outside the explicit read allowlist**. Physical DFS results below are a diagnostic variant. No handoff, fresh-case opening, Eye content access or gate credit occurred.

**Stage 0 passes.** Both 1,027-character known-key round trips pass. Independent brute force tests 544,320 seven-card keys; original, catalogue-first and vote-first orders exhaust the same five texts, with exact replay. Full-size adapter LM/objective values match native receipts. True-four-frequent-row oracles, plus identity and blank names, yield 0 certificates in 300 seconds each under original emit DFS; both explain all 511 supplied emissions. These are report-only controls.

**Votes.** Same spent plants: 29 cards, 27 rows, unknown names, 511/1,027 prefix characters supplied. Structural identity a is excluded from frequent top-k counts. Every endpoint has 0/4 frequent rows exact. New EN/FI exact-row counts are 6/6/5 and 4/4/5. Three 600-native-second restarts use seeds 1384101–103 / 1384201–203 and cached initialization, allowing more annealing than historical inclusive-600. Reused 1379 null: annealer seed 1384301, independent legal initializer 1384399 after a zero-search CLI failure. Pool final saved trajectories plus new endpoints; ties retain source order. Full rows/grades: `ROW_VOTES.tsv`, `ENDPOINTS.json`.

True-row vote ranks among the top eight nonidentity letters by **supplied-prefix** frequency:

{chr(10).join(rank_lines)}

**Exact calls.** V: whole-row DFS, descending supplied frequency, votes first then every other legal catalogue row; blank names/rows, no beam. H: original emit DFS, top-voted k=1/2/4/6 rows fixed, names blank. Inherited propagators/catalogue are unchanged. A physical leaf adapter replaces another excluded dependency and passes toy/full-size checks. Original S-priority and smoother-null comparisons remain blocked.

{chr(10).join(table)}

Worst/best accuracy is undefined for every empty set. All sets abstain under 1360; there is no recovered alternative requiring an equivalence proof. The frozen −2.46 unknown order-4 floor and 0.00533242768 S-gap margin are preserved. Truth S ranks cannot be computed without S. Null: zero certificates/readable texts; projected bodies also incoherent. Its different initializer prevents matched-pipeline gate credit. No handoff qualifies.

Wrong first-row diagnostics: {stage3text}

Start **2026-11-17T19:09:03Z**; initial disk **82.40 GiB**. One timed/reaped worker/thread; 3 GiB RSS guard, 6 GiB launch floor. Scope/setup gaps are recorded in `SCOPE.json`, `PRELAUNCH_CORRECTIONS.json`, `NULL_INIT_FIX.json`. Compact receipts: `results/annealseed_1384_20261117/`; ignored bulk: `generated/as1384/`.

NEXT: Re-run the original S-ranked vote-seeded comparison with its inherited scoring files explicitly included in the input allowlist.
'''
 (ROOT/'notes/ANNEALSEED_20261117.md').write_text(note)
 dev='V '+','.join(z['language']+':'+str(z['distinct_texts']) for z in v)+' certificates; frozen S-selection blocked by input allowlist; no handoff'
 pending=f'''Step 1384 checked whether annealer row votes could guide complete W4 refill on the same half-known synthetic development plants. The physical comparison produced {sum(z['distinct_texts'] for z in v)} vote-ordered certificates, while the original S-ranked comparison remains incomplete because its scoring files are outside the explicit read allowlist; no fresh or Eye run and no handoff occurred.

|Date|Step|Tracked-number experiment|Model|Known|Development result|Budget|Evidence|
|---|---:|---|---|---:|---|---|---|
|2026-11-17|1384|annealer votes + exact refill|W4, names unknown, 29 cards|50%|{dev}|900 s per plant|[Report](../ANNEALSEED_20261117.md); results/annealseed_1384_20261117/|

|Idea|Expected observation|Test|Tier 1 result|
|---|---|---|---|
|Use annealer per-letter row votes as exact refill child order.|Correct frequent rows rise early enough for certified ≥98% texts.|Three600s restarts per EN/FI plant, own null vote pool; complete900s V and300s hard-seed ladder; independent physical replay.|UNCLEAR for the requested frozen method: inherited S inputs forbidden; complete physical comparison recorded, no gate credit. NEXT: original S-ranked comparison with its tables explicitly allowlisted.|
'''
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
 (ROOT/'notes/pending/step1384_IDEAS_ROWS.md').write_text(pending)
 # The parent monitor closes/reaps this certifier before its resource audit.

if __name__=='__main__':finish()
