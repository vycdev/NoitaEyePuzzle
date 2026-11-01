print('787_LEDGER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
def run():
 checkpoint('ledger_before');facts=read(D/'REPORT_FACTS.json');label=facts['labels']['pooled'];p=ROOT/'notes/IDEAS.md';text=p.read_text();marker='<!-- arc-family step787 -->'
 assert marker not in text
 # Replace the five-sentence daily summary, preserving the entire older ledger.
 lines=text.splitlines();old=lines[:5];assert len(old)==5
 plainA={'Q4_CANDIDATE':'met the frozen statistical candidate rule','Q4_KEEPS':'kept its advantage over the controls','Q4_FADES':'lost its required advantage over the controls','Q4_MIXED':'gave mixed statistical results'}.get(label['A'],'could not receive a statistical conclusion')
 plainB={'ARC_JOINS':'the comparable single-cycle machine also met the family rule','ARC_LATE_ONLY':'the comparable single-cycle machine improved only the late matches','FRAME_ONLY':'the twin frame retained the late-match advantage','ARC_MIXED':'the source of the late-match advantage remains mixed'}.get(label['B'],'the family comparison remains unresolved')
 summary=['On November 1, the Eye messages remain unreadable.', 'Fresh synthetic trials checked the chosen twin-cycle machine and separated its confined swaps from its cycle frame.', f"The chosen machine {plainA}, and {plainB}.", 'Every primary trial completed with separate physical, source, detector and table checks, and the real messages were neither read nor fitted.', 'The next proposed task is to explain short-support returns using a source-conditioned calculation on untouched public books.']
 compact=read(D/'MAIN_COMPACT_TABLES.json')['groups'];numbers='; '.join(f"{a} CMm5={compact[a+'/all']['events']['CMm5']['k']}, LATE5={compact[a+'/all']['events']['LATE5']['k']}"for a in ['Q4','I_ARC','Q4_WIDE','I_SB3L'])
 section=[marker,'## Step787 — fixed q4 and arc family','', '|Date / Tier / ID|Hypothesis and frozen test|Result and scope|','|---|---|---|',f"|2026-10-31 /Tier1 /787-FRESH|Does fixed784 q4 replicate on fresh paired SB3L against782 IRREG/K0 and own nulls, with full integrated rehearsal first?|UNCLEAR / {label['A']}; seven primaries4096, own nulls1024, report-onlyD01024. {numbers}. No Eye fit, readable unknown text, key-bit removal or recovery credit. [Report](ARC_FAMILY_20261031.md).|",f"|2026-10-31 /Tier1 /787-ARC|Short-support IRREG versus twin q4 and wide twins; same bank/delay/swap laws, no outcome/key selection.|UNCLEAR / {label['B']}; I_ARC support14/13, both alphabets; all three new laws legal on128 keys each. Exact paired CMm5/LATE5, all language splits and intervals in the report. Lead review alone applies the frozen ranking rule.|", '|2026-10-31 /Tier1 /787-KERNEL|Exact reader-overlap gap2 law, saved arithmetic, finite public-word-free prime controls and nominal descriptions.|DESCRIPTIVE: quoted784 counts confirmed174 CMm5/1144 LATE5; exact stationary iid FIFO3 kernel plus RAIL modulo41 convolution; natural-source correlations remain open. Gap2 selects nothing. Initial R63 proxy and cyclic-naming corrections are explicitly recorded; no verdict values changed.|']
 for v in read(D/'UNBUILT_IDEAS.json')['ranked']:section.append(f"|2026-10-31 /Tier1 /787-U{v['rank']}|{v['idea']}|UNBUILT;{v['minutes']}min, subjective plausibility{v['subjective_plausibility']}, cheapness×plausibility{v['cheapness_times_plausibility']:.3g};0 empirical credit.|")
 pending=[];fold=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  content=q.read_text();pending.append(dict(path=str(q.relative_to(ROOT)),sha256=filehash(q),bytes=q.stat().st_size));fold.extend(['',content.rstrip()])
 p.write_text('\n'.join(summary)+'\n\n'+'\n'.join(section)+'\n'+('\n'.join(fold)+'\n'if fold else'')+'\n'+'\n'.join(lines[5:]).lstrip()+'\n')
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):q.unlink()
 write(D/'PENDING_FOLD.json',dict(files=pending,deleted_after_fold=True,previous_summary=old))
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='k0-source-side-lateness');node['observed']+=f" Step787 fixed-q4 arc-family: {label}; seven primary4096, three own-null1024, report-onlyD01024, all quotas/validation complete. {numbers}. No unknown readable text or Eye fit."
 node['limits']+=' Step787 q4 and geometry/source/card choices are post hoc; all interpretation is conditional on map/site plaintext equalities. Short-gap iid identities do not assert natural-language independence. Only lead review may apply the frozen ranking rule; no key bits or Eye-run permission.'
 node['next']=read(D/'UNBUILT_IDEAS.json')['ranked'][0]['idea']
 for path,labeltext in [('notes/ARC_FAMILY_20261031.md','Step787 fresh fixed-q4 replication and support/frame contrast'),('results/arc_family_20261031/FINAL_LABEL.json','Frozen two-part first-match result'),('results/arc_family_20261031/VALIDATION.json','Physical/source/null replay, corner recount and empty rebuild')]:
  if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label=labeltext))
 mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');checkpoint('ledger_complete',pending_files=len(pending),existing_map_node=node['id'])
if __name__=='__main__':run()
