"""Prepare a separate clean replay while preserving delivered frozen protocols."""
import json,subprocess,sys
import marathon9_run as M

def main():
    p=M.verify();M.clock('replay bootstrap before');M.clock('Stage A before references/freeze')
    assert not (M.GEN/'marathon9_counter').exists(),'use a clean replay generated directory'
    for folder in ['tmp','cache','pycache']:(M.GEN/folder).mkdir(parents=True,exist_ok=True)
    packet=M.ref_manifest('main_packets.jsonl');scores=M.ref_manifest('main_scores.jsonl')
    node=json.loads(M.child('oracle',dict(packets=str(packet)),'replay_oracle_node.json').read_text())
    assert node==M.read('ORACLES.json')['node']
    old={(x['law'],x['trial']):x for x in M.rows(scores)}
    for q in [x for x in M.rows(packet) if x['law']=='m16'][:4]:
        s,_=M.C.score(q);s.update(law=q['law'],trial=q['trial'],key_hash=q['key_hash'],language=q['language'])
        assert s==old[q['law'],q['trial']]
    subprocess.run(['clang++','-O2','-std=c++17',str(M.ROOT/'scripts/repetition_counter_20261029.cpp'),'-o',str(M.GEN/'marathon9_counter')],check=True,cwd=M.ROOT,env=M.C.env())
    M.clock('replay bootstrap complete');M.clock('Stage A complete frozen checkpoint')

def finish():
    # The delivered primary protocol selects zero probes. These are replay
    # clock receipts only, without changing its immutable probe decision.
    M.clock('Stage D before optional decision');M.clock('Stage D skipped complete checkpoint')

if __name__=='__main__':
    finish() if len(sys.argv)>1 and sys.argv[1]=='finish' else main()
