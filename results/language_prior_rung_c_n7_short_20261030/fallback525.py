"""Conditional N9 timing only; no partial catalogue is graded."""
from base525 import *
def main():
    assert read('CALIBRATION.json')['selected_L'] is None;clock('stage4_N9_before')
    stem=generate(525300000,13,'en');ans=read(f'generated/evaluator/{stem}.answer.json');p=params(13);p['n']=9
    key=old.make_key(p,random.Random(525300001));ct=old.encode(key,ans['plaintext']);assert physical(key,ans['plaintext'])==ct
    save(f'generated/solver/{stem}.input.json',dict(tag=525300000,language='en',params=p,ciphertext=ct))
    save(f'generated/evaluator/{stem}.answer.json',dict(key=key,plaintext=ans['plaintext'],book=ans['book']))
    flat=canon(x for b in ct for x in b);q=split(flat,p['lengths']);path=ROOT/f'generated/solver/{stem}.native';out=path.with_suffix('.n9.tsv')
    path.write_text('9\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in q)+'\n')
    proc=subprocess.run([str(ROOT/'generated/enumerate_n9_525'),str(path),str(out),'1200'],capture_output=True,text=True,check=True,timeout=1260)
    stats=json.loads(proc.stderr);fullblocks=math.comb(8,2)*math.factorial(9)
    # For each shuffle k reader preimages lie outside F. Their legal action
    # domains have sizes g for an inside preimage, C(N,2)-f otherwise.
    fulltuples=math.comb(8,2)*sum(math.comb(3,k)*math.comb(6,k)*math.factorial(3)*math.factorial(6)*6**(3-k)*33**k for k in range(4))
    fraction=stats['blocks']/fullblocks;tuple_fraction=stats['key_combinations_containing_first_label']/fulltuples
    save('N9_TIMING.json',dict(status='CAPPED' if stats['capped'] else 'COMPLETE',stats=stats,full_shuffle_reader_blocks=fullblocks,fraction=fraction,full_legal_tuples=fulltuples,tuple_fraction=tuple_fraction,extrapolated_seconds=stats['seconds']/fraction,tuple_extrapolated_seconds=stats['seconds']/tuple_fraction,input_sha256=digest(ROOT/f'generated/solver/{stem}.input.json'),partial_tsv_sha256=digest(out),caveat='Single-packet, traversal-order-dependent linear extrapolation; partial catalogue never graded.',checkpoint=clock('stage4_checkpoint')))
if __name__=='__main__':main()
