"""Final immutable-pin audit and ignored bulk manifest, no new puzzle census."""
from m69c_989_common import *
def main():
 pins=read(R/'PINS989.json')['pins'];checks={p:sha(ROOT/p)==h for p,h in pins.items()};assert all(checks.values());fr=read(R/'FREEZE989.json');code={p:sha(ROOT/p)==h for p,h in fr['code_hashes'].items()};assert all(code.values());binaries={n:sha(G/n)==h for n,h in fr['binaries'].items()};assert all(binaries.values());sources={row['path']:sha(ROOT/row['path'])==row['sha256']for row in read(R/'SOURCE_FREEZE989.json')['audit']};assert all(sources.values())
 write(R/'FINAL_PIN_AUDIT989.json',dict(label='PASS',reused=checks,frozen_code=code,binaries=binaries,source_metadata=sources,packet_sha256=sha(G/'EYE_INPUT.json')if(G/'EYE_INPUT.json').exists()else None))
 rows=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()and'/cache/'not in str(p)and'/tmp/'not in str(p)];write(R/'GENERATED_MANIFEST989.json',dict(rows=rows,bytes=sum(x['bytes']for x in rows)))
 print('PIN AUDIT PASS; generated files',len(rows),flush=True)
if __name__=='__main__':stage('final_audit',main)
