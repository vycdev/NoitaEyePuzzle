"""Authenticate only the named 624 closure, then copy its public definitions."""
import pathlib,json,hashlib,shutil,datetime
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';S=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/fine_inheritance_dose_forward_20261030')
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_utc':'2026-10-30T10:20:45Z','factory':{},'624':{},'controls':{},'duplicate_check':'IDEAS/map exact phrase and 569/592/615/624 review: finer fresh K0 90/95/98/100 not present; no dependency on 644–655'}
x=json.loads((S/'INPUTS.json').read_text())
for rel,want in x['factory'].items():
 src=S/'generated/factory'/rel;got=pin(src);assert got==want,(rel,got,want)
 dst=G/'factory'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);receipt['factory'][rel]=got
seal=json.loads((S/'FINAL_PRECONTROL_SEAL.json').read_text())
for rel,want in seal['files'].items():
 if rel.startswith('results/fine_inheritance_dose_forward_20261030/'):
  sub=rel.split('/',2)[2];src=S/sub;assert pin(src)==want,rel;receipt['624'][sub]=want
for name in ['postcheck.py','PROCESS_AUDIT.json','ROWS.json','GENERATED_MANIFEST.json']:
 receipt['624'][name]=pin(S/name)
# Only exact named synthetic control archives; copied to owned ignored storage.
for label,src in [('569',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_source_order_equivalence_v2_20261030/generated/main/raw.jsonl')),('624',S/'generated/main/packets.jsonl')]:
 got=pin(src)
 if label=='569':assert got==seal['files'][str(src)]
 else:
  manifest=json.loads((S/'GENERATED_MANIFEST.json').read_text());receipt['624_packet_manifest_format']=type(manifest).__name__
 shutil.copyfile(src,G/f'control_{label}.jsonl');receipt['controls'][label]={'path':str(src),**got}
shutil.copyfile(S/'generated/books.json',G/'books.json')
for f in ['books.cjs','physical.py']:shutil.copyfile(S/f,P/f)
# Independent graph definition copied for cross-check, never prior numerical rows.
shutil.copyfile(G/'factory/results/threshold_neighbourhood_census_20261030/graph.py',P/'graph_definition.py')
(P/'AUTHENTICATION.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
