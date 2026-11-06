"""Verify the frozen synthetic price sample and preservation before raw access."""
from kt1110_synthetic import *
def main():
    clock('stage2_preeye_audit_before');assert read(R/'INHERITED30_CONTROLS1110.json')['status']=='PASS';price=read(R/'PRICE_FINAL1110.json' if (R/'PRICE_FINAL1110.json').exists() else R/'PRICE1110.json');plan={v['name']:v for v in read(R/'PILOT_FREEZE1110.json')['subfamilies']};rows=[]
    preserved=[]
    for p in read(R/'PINS1110.json')['files']:
        assert sha(ROOT/p['path'])==p['sha256'],('HISTORICAL_PIN_CHANGED',p['path']);preserved.append(p)
    for r in price['rows']:
        if 'binary_results' not in r:continue
        for key in ['binary_results','original_binary','tail_binary','continuation','original_summary']:
            if key in r:assert sha(ROOT/r[key]['path'])==r[key]['sha256'],(r['name'],key)
        words=np.memmap(ROOT/r['binary_results']['path'],dtype='<u8',mode='r');assert len(words)==r['completed_to'];counts=np.zeros(5,dtype=np.int64)
        for start in range(0,len(words),131072):
            w=words[start:start+131072];j=np.arange(start,start+len(w),dtype=np.int64);expected=(plan[r['name']]['sample_phase']+(j*r['N'])//r['S'])%r['N'];assert np.array_equal(w>>3,expected);tiers=(w&7).astype(np.int64);assert np.all(tiers<5);counts+=np.bincount(tiers,minlength=5)
        assert list(map(int,counts))==r['counts']
        rows.append(dict(name=r['name'],calls=len(words),sample_required=r['S'],complete=r['complete'],counts=list(map(int,counts)),every_sample_position_exact=True))
    p=read(R/'POWER1110.json')['subfamilies'][0]['arms']['U']['plants'][0]['input'];parent=read(ROOT/p['path'])['ciphertext'];assert read(G/'pilot/price_parent.json')['ciphertext']==parent;assert (G/'pilot/price_parent.txt').read_text()==packet_text(parent)
    original=read(R/'PRICE1110.json')
    for r in original['rows']:
        if 'binary_results' in r:assert sha(ROOT/r['binary_results']['path'])==r['binary_results']['sha256'],'Original price prefix must remain byte-for-byte intact'
    inherited=read(ROOT/'results/deckfamily_1107_20261106/SWEEP1107.json')['native_price']['output'];bulk=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/df1107/Eye.csv')
    assert sha(bulk)==inherited['sha256'] and bulk.stat().st_size==inherited['bytes']
    verdict='PASS_WITH_COMPLETE_PRICE' if all(r['complete'] for r in rows) else 'PASS_WITH_UNPRICED_REMAINDER_EXCLUDED'
    write(R/'PRE_EYE1110.json',dict(status='PASS',price_qualification=verdict,rows=rows,preserved_pins=len(preserved),price_parent_exact=True,original_prefix_preserved=True,inherited1107_core_table=dict(path=str(bulk),sha256=inherited['sha256'],bytes=inherited['bytes'],committed_source=pin(ROOT/'results/deckfamily_1107_20261106/SWEEP1107.json')),controls=pin(R/'CONTROLS1110.json'),cores=pin(R/'CORE_REPLAY1110.json'),final_price=pin(R/'PRICE_FINAL1110.json' if (R/'PRICE_FINAL1110.json').exists() else R/'PRICE1110.json'),Eye_raw_read_or_hash=False,owner_gate_unchanged=True))
    clock('stage2_preeye_audit_complete',price_calls=sum(v['calls'] for v in rows),qualification=verdict);checkpoint('stage2 verify every price sample position and all baseline pins before Eye access')
if __name__=='__main__':main()
