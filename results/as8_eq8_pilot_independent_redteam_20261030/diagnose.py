"""Post-seal schema-aware diagnosis only; does not alter the sealed science."""
import hashlib,json,pathlib,statistics,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];HERE=pathlib.Path(__file__).resolve().parent
G=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon23_late_returns_no_reader_20261030/generated')
M=json.loads((ROOT/'results/marathon23_late_returns_no_reader_20261030/GENERATED_MANIFEST.json').read_text())
def load(name):
 p=G/name;b=p.read_bytes();q=next(x for x in M['files'] if x['path'].endswith('/generated/'+name));assert len(b)==q['bytes'] and hashlib.sha256(b).hexdigest()==q['sha256'];return [json.loads(x) for x in b.splitlines()]
def main(rawfile,scorefile,outfile):
 own=json.loads(pathlib.Path(rawfile).read_text());s=json.loads(pathlib.Path(scorefile).read_text())['scores'];si={(x['trial'],x['id'],x['kind']):x for x in s};P={(x['trial'],x['id']):x for x in load('pilot_packets.jsonl')};Q={(x['trial'],x['id']):x for x in load('pilot_scores.jsonl')};rows=[];tables={}
 for r in own:
  t,a,k=r['trial'],r['id'],r['kind'];ident=a+('_NULL' if k=='null' else '');p=P[t,ident];parent=P[t,a];q=Q[t,ident];z=si[t,a,k];key=r['key'];pk=parent['key'];fields={'source_hash':r['source_hash']==p['source_hash'],'source_plaintext':r['pt']==parent['pt'],'read':key['read']==pk['read'],'base_deck':key['deck']==pk['deck'],'reservoirs':key['regionF']==pk['regionF'] and key['regionN']==pk['regionN'],'shuffle':key['S']==pk['S'],'core_actions':key['actions']==pk['actions'],'core_tapes':key['core_pairs']==pk['core_pairs'],'ciphertext':r['S']==p['S'],'null_receipt':r['receipt']==p.get('null_receipt') if k=='null' else None,'lag_counts':z['lag_counts']==q['lag_counts'],'opportunities':z['opportunities']==q['opportunities'],'S2':z['S2']==q['S2'],'E8':z['E8']==q['E8'],'support':z['support']['best']==q['triangle_agreements'],'conflict_veto':bool(z['support']['conflicts'])==bool(q['triangle_failures']),'flags':z['floors']==q['hits'],'joint':z['joint']==q['joint']};rows.append({'trial':t,'arm':a,'kind':k,'own_base_m':key['m'],'producer_base_m':pk['m'],'fields':fields})
 for a in ('K0','LF4','AS8','EQ8'):
  for k in ('original','null'):
   pid=a+('_NULL' if k=='null' else '');pp=[Q[t,pid] for t in sorted({r['trial'] for r in own})];zz=[si[r['trial'],a,k] for r in own if r['id']==a and r['kind']==k]
   tables[a+'_'+k]={'producer':{'S2':statistics.median(v['S2'] for v in pp),'E8':statistics.median(v['E8'] for v in pp),'support':statistics.median(v['triangle_agreements'] for v in pp),'joint':sum(v['joint'] for v in pp),'triangle':sum(v['hits']['triangle_agreements'] for v in pp)},'own':{'S2':statistics.median(v['S2'] for v in zz),'E8':statistics.median(v['E8'] for v in zz),'support':statistics.median(v['support']['best'] for v in zz),'joint':sum(v['joint'] for v in zz),'triangle':sum(v['support']['flag'] for v in zz)}}
 fields=rows[0]['fields'];coverage={f:{'equal':sum(r['fields'][f] is True for r in rows),'compared':sum(r['fields'][f] is not None for r in rows)} for f in fields}
 pathlib.Path(outfile).write_text(json.dumps({'rows':rows,'coverage':coverage,'tables':tables,'diagnosis':'The TB3 source adapter used m=8 instead of historical m=16 before the RA12 core factory. This changes base deck/reservoir/shuffle and inherited eight-swap tapes. No rerun or regrading.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main(*sys.argv[1:])
