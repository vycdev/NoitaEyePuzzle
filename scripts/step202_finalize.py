import datetime,hashlib,json,pathlib,sys
P=pathlib.Path('results/self_window_complete_screen_20261029');G=P/'generated'
def pin(p):
 p=pathlib.Path(p);data=p.read_bytes();return {'path':str(p),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def verify(pins):
 for x in pins:assert pin(x['path'])==x,('changed',x['path'])
def main():
 if sys.argv[1]=='rehearsal':
  p=G/'finalizer_rehearsal.json';p.write_text(json.dumps({'positive':True,'negative':False,'provenance':None},sort_keys=True)+'\n');pins=[pin(p)];verify(pins);parsed=json.loads(p.read_text());assert parsed=={'positive':True,'negative':False,'provenance':None};(P/'FINALIZER_REHEARSAL.json').write_text(json.dumps({'pass':True,'json_hash_verified':True,'null_provenance_preserved':True,'pin':pins[0]},indent=2)+'\n');return
 seal=json.loads((P/'CODE_SEAL.json').read_text());verify(seal['pins']);assert json.loads((P/'VALIDATION.json').read_text())['pass'] and json.loads((P/'ROUNDTRIPS.json').read_text())['pass'];v=json.loads((G/'validation_selection.json').read_text());rr=json.loads((P/'ROUNDTRIPS.json').read_text())['packets'];assert sorted(x['index'] for x in rr)==sorted(v['codec']);assert len(v['negative'])==96
 files=[pin(G/'counts.jsonl'),pin(G/'validation_selection.json'),pin(G/'producer_roundtrip.json'),pin(G/'historical16.json')];verify(files)
 (P/'GENERATED_MANIFEST.json').write_text(json.dumps({'status':'validated','files':files},indent=2)+'\n');(P/'FINALIZER.json').write_text(json.dumps({'pass':True,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'code_pins_verified':len(seal['pins']),'positive':len(v['positive']),'negatives':len(v['negative']),'physical_codecs':len(v['codec']),'generated_files_verified':len(files)},indent=2)+'\n')
if __name__=='__main__':main()
