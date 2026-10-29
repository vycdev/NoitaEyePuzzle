"""Derived seed ledger for sealed trials; no new source or key draws."""
from census import *
clock('seed ledger before');out=[]
for stage in ['pilot','main']:
 bases=records(GEN/(stage+'_bases.jsonl'));qs=writer.read(GEN/(stage+'_packets.jsonl'))
 for b in bases:
  t=b['trial'];group=[x for x in qs if x['trial']==t];ctx={}
  for x in group:
   if x['id']!='BC4':continue
   k=x['key'];A=len(k['read']);seen=set()
   for pt in x['pt']:
    h=[A]*4
    for a in pt:
     seen.add(tuple(h));h=h[1:]+[k['pi'][a]]
   ctx['control' if x['control'] else 'original']=[{'h':list(h),'seed_uint32':candidate.PRF(249000000,'context','BC4',t,list(h)).s} for h in sorted(seen)]
  seeds={'source_base_raw':202610292314+300000000+t*107,'motif_raw':202610290103+500000000+t*137,'forced_positions_raw':202610290201+700000000+t*151,'reader_key_raw':202610290543+400000000+t*109}
  seeds={k:{'raw':v,'uint32':v&0xffffffff} for k,v in seeds.items()}
  seeds.update(base_shuffle_uint32=candidate.PRF(109000000,'key',16,3,t).s,edits_uint32=candidate.PRF(121000000,'source','TB3',t).s,core_uint32=candidate.PRF(249000000,'core8',t).s,quenched_uint32=candidate.PRF(249000000,'quenched',t).s,null_uint32=candidate.PRF(249000000,'null',t).s)
  out.append(dict(stage=stage,trial=t,language=b['language'],book=b['book'],seeds=seeds,context=ctx,source_rejections=b['rejections'],source_attempts=b['structural_attempts'],base_key_attempts=b['key']['attempts'],candidate_core_attempts=next(x['key']['core_attempts'] for x in group if x['id']=='BC4')))
p=GEN/'seed_ledger249.json';p.write_text(json.dumps(out,separators=(',',':'))+'\n');save('SEED_LEDGER249.json',dict(status='PASS',groups=len(out),file=pin(p),scope='Derived from closed inputs; raw integer seeds and effective uint32 for historical sources/base-reader, hash seeds for base-shuffle/edit/core/quenched/null, every observed BC4 context PRF seed, and rejection histories. No new draws.'))
clock('seed ledger checkpoint')
