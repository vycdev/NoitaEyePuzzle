"""Freeze only derivable configuration metadata; no Eye payload read/hash."""
from m79_1044_io import *
clock('stage3_protocol_before')
pilot=read(R/'PILOT1044.json');passing=pilot['passing'];assert passing
K=len(passing);entries=[];per_candidate={}
framed=ROOT/'results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json'
source=framed if framed.exists() else ROOT/'data/derived/messages.json'
for model in passing:
    byq={}
    for cfg in configurations(model):byq.setdefault(tuple(cfg['q']),[]).append(cfg['id'])
    own=[]
    for q,aliases in byq.items():
        j=len(entries);row=dict(j=j,candidate=model,config=min(aliases),aliases=aliases,q_sha256=digest(list(q)),null_seeds=[1044900000+4*j+i for i in range(4)])
        entries.append(row);own.append(row)
    per_candidate[model]=len(own)
    write(R/f'EYE_PROTOCOL_{model}1044.json',dict(status='FROZEN_BEFORE_FIRST_EYE_PAYLOAD_ACCESS',candidate=model,
        model='A27 A4, reset each of9bodies, emit then update, full supplied naming from finite framing prior; no plaintext cribs, language, key emission or speculative naming branches.',
        key_domain='All729 x,k roots per unique naming, each in0..26; final fields0,0',entries=own,
        inputs=dict(source_path=str(source),framed_packet_sha256_inherited_959='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',raw_source_sha256_if_rebuild='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',framing='959marker stripped once; fixed public body order/lengths'),
        null_law='Unchanged1030/947/759; independent959certificate. Four fresh nulls per unique naming, all counted before any Eye counts; no redraw.',
        null_seal='All candidate null outputs hash-sealed and pushed before any Eye count call.',
        primary_pair='Each unique naming j pairs its Eye survival indicator with its predeclared i=0 null indicator. Other three nulls report matched sensitivity; never treat four copies of the same Eye entry as four independent pairs.',
        signal_test='One-sided exact paired binary discordance/McNemar binomial tail: b=Eye survives/null0 dies,c=Eye dies/null0 survives,p=sum(C(b+c,t),t=b..b+c)/2^(b+c); no discordance gives1. Strict p<.01/K.',
        K=K,strict_threshold=.01/K,scope='Configuration-level paired calculation under the stipulated paired exchangeability model. All entries share one public Eye packet, so no independent-message or family-level significance claim. Null builder is feasibility-conditioned, with no mixing guarantee.',
        physical_recheck='Seed1044920000+candidate index;20random deadEye and20random deadnull entries, all729roots each; every survivor. Separate physical-position checker, no P1 includes; counts must agree exactly.',
        success='Legality survivor is OPEN only; no reading claim. Stage4 only on surviving, powered candidates: exposed4parent P1 naming at300s,>=3/4owner passes; then one fresh4plant/8negative gate fromRESERVATIONS1044 with frozen seeds/budget/selection, outputs sealed before answers; only a pass authorizes one survivor-only Eye decode plus matched nulls.',
        pins=dict(build=pin(R/'BUILD1044.json'),controls=pin(R/'CONTROLS1044.json'),pilot=pin(R/'PILOT1044.json'),model=pin(ROOT/'scripts/m79_1044_models.py'),counter_source=pin(ROOT/'scripts/m79_1044_counts.cpp'),null_source=pin(ROOT/'scripts/efrt959_nulls.py')),
        unexamined_prediction='Does this exact framing-derived complete naming prior admit all nine Eye bodies more often than matched structural nulls? No Eye payload was used to define or rank the recipes. Public lengths, all36opening equality forks and18interior isomorph facts were already exposed.',
        numerical_workers=1,cap_seconds_per_entry=30,eyes_read_before_freeze=False))
write(R/'EYE_PLAN1044.json',dict(status='FROZEN',passing=passing,K=K,entries=entries,per_candidate=per_candidate,unique_entries=len(entries),null_entries=4*len(entries),eye_source=str(source),frozen_model=pin(ROOT/'scripts/m79_1044_models.py'),frozen_counter=pin(G/'counts'),frozen_physical=pin(G/'physical_checker'),frozen_table=pin(tablepath()),frozen_null=pin(G/'null947.dylib')))
clock('stage3_protocol_complete',unique_entries=len(entries),null_entries=4*len(entries),threshold=.01/K)
checkpoint('stage3 freeze four counts-first Eye protocols before payload access')
