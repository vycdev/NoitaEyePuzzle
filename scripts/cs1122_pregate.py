"""Independent literal plaintext replay before the sole actual-puzzle import."""
from cs1122_verify import *
def main():
    clock('stage3_independent_gate_replay_before');assert read(R/'GATE1122.json')['passed'];seal=read(R/'GATE_INPUT_SEAL1122.json');out=read(R/'GATE_OUTPUT_SEAL1122.json');selection=read(R/'GATE_SELECTION_SEAL1122.json');members={r['uid']:r['model'] for r in read(R/'MEMBERS1122.json')};records=[]
    for row in out['rows']:
        ct=read(ROOT/seal['nulls' if row['kind']=='null' else 'cases'][row['case']]['packet']['path'])['ciphertext'];r=read(ROOT/row['result']['output']['path']);records.extend((members[row['uid']],ct,key) for key in r['keys'])
    for i,p in enumerate(seal['cases']):
        a=read(ROOT/p['answer']['path']);records.append((a['model'],a['ciphertext'],dict(inverse_naming=inverse(a['naming']),h=a['h']),a['plaintext']));chosen=next(r for r in selection['plants'] if r['case']==i);s=read(ROOT/chosen['selection']['path'])['selected'];records.append((members[s['uid']],a['ciphertext'],s['key'],s['plaintext']))
    # The new independent input adapter is checked on four historical supplied
    # keys as well; these are implementation controls, not fresh gate cases.
    for row in read(R/'CONTROLS1122.json')['supplied_key']:
        a=read(ROOT/row['fixture']['path']);records.append((a['model'],a['ciphertext'],dict(inverse_naming=inverse(a['naming']),h=a['h']),a['plaintext']))
    p=G/'pregate/literal.txt';p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w') as f:
        f.write(str(len(records))+'\n')
        for record in records:replay_record(f,*record)
    binary=G/'pregate/literal';source=ROOT/'scripts/cs1122_literal.cpp';subprocess.run(['clang++','-O2','-std=c++17',str(source),'-o',str(binary)],check=True);result=json.loads(subprocess.check_output([str(binary),str(p)],text=True));write(R/'GATE_LITERAL_REPLAY1122.json',dict(**result,input=pin(p),source=pin(source),binary=pin(binary),reported_plaintext_equality=True,scope='Every gate key representative, all four planted original keys, all four selected exact texts and four historical supplied-key controls. Independent swap-then-rotate physical arrays. No Eye packet access.'))
    clock('stage3_independent_gate_replay_complete',**result);checkpoint('stage3 independent physical gate plaintext and key replay before Eye freeze')
if __name__=='__main__':main()
