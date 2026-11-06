"""Count-only adapter controls before the Eye freeze, all inputs synthetic."""
from m92_1120_sources import *
def main():
 clock('stage4_count_adapter_controls_before')
 subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m92_1120_count.cpp'),'-o',str(G/'count')],check=True)
 rows=[]
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);o,c=solve(r['model'],x['ciphertext'],f'count_reduced_{r["model"]}',n=x['n'],A=x['A'],switch=x['switch'],cap=20,count_only=True)
  old=read(ROOT/r['reduced']['native']['output']['path']);keys=lambda p:{(z['key'],tuple(z['naming'])) for z in map(json.loads,Path(p).read_text().splitlines())}
  assert o['status']=='COMPLETE' and o['accepted_keys']==old['accepted_keys'] and o['selected'] is None and o['witnesses']==[]
  assert keys(ROOT/c['all_keys']['path'])==keys(ROOT/r['reduced']['native']['all_keys']['path'])
  assert all('text' not in json.loads(line) for line in (ROOT/c['all_keys']['path']).read_text().splitlines())
  rows.append(dict(model=r['model'],keys=o['accepted_keys'],full_key_sets_equal=True,no_plaintext_fields=True,call=c))
 write(R/'COUNT_CONTROLS1120.json',dict(status='PASS',rows=rows,scope='Only output suppression changes; same physical key census and pruning. Reduced key fields exactly equal the already brute/CP-certified complete sets. Every future Eye/null census uses countonly: no plaintext, language table, witness text or selected text emitted.',source=pin('scripts/m92_1120_count.cpp'),solver=pin('scripts/m92_1120_solver.py')))
 clock('stage4_count_adapter_controls_complete',comparisons=len(rows));checkpoint('stage4 qualify plaintext-free Eye census output adapter')
if __name__=='__main__':main()
