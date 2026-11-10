from fx1271_common import *
class FastNative(Native):
    def __init__(self,ws,base):
        self.ws=ws;self.base=base;self.atoms=[((w['i'],w['s']+k),(w['j'],w['t']+k)) for w in ws for k in range(w['n'])]
        self.lib=ctypes.CDLL(str(G/'fast.dylib'));self.fn=self.lib.ms1269_oracle
        P=ctypes.POINTER(ctypes.c_int);self.fn.restype=ctypes.c_char_p;self.fn.argtypes=[P,P,ctypes.c_int,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int,P,ctypes.c_int]

def run():
    clock('fast_census_check_before')
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/fx1271_fast.cpp','-o',str(G/'fast.dylib')],check=True,timeout=120)
    cs=contract();ct=eye();checks=0
    for tag,c in cs.items():
        sets=c['optimal_edit_sets'] if tag=='S3' else read(G/'U_OPTIMA.json')
        indices=sorted(random.Random(1271001).sample(range(len(sets)),30))
        for trim in range(3):
            ws=[dict(w,s=w['s']+trim,t=w['t']+trim,n=w['n']-2*trim) for w in c['original_windows'] if w['n']>2*trim]
            old=Native(ws,c['background']);new=FastNative(ws,c['background'])
            for index in indices:assert old.run(ct,sets[index])==new.run(ct,sets[index]);checks+=1
    # Fresh artificial legal plants, every requested law, both geometries.
    ns=dict(globals());defs(G/'frozen/ms1269_controls.py',{'load_key','encode','physical','validate_one'},ns);key=ns['load_key']()
    for tag,c in cs.items():
        old=Native(c['original_windows'],c['background']);new=FastNative(c['original_windows'],c['background']);d=source_dsu(c['original_windows'],c['background'],c['best_edit_cells'])
        gs=collections.defaultdict(list)
        for v in range(sum(L)):gs[d.find(v)].append(v)
        for index,law in enumerate(['C0nd','W16','W12','W8','L1249']):
            rng=random.Random(127177700+index);raw=[rng.randrange(27) for _ in CELLS]
            for gg in gs.values():
                for v in gg:raw[v]=raw[min(gg)]
            pt=[raw[o:o+n] for o,n in zip(OFF,L)];deck,moves,_=key(law,127188800+index);cipher,states=ns['encode'](pt,deck,moves)
            mm=old.run(cipher,c['best_edit_cells']);assert mm==new.run(cipher,c['best_edit_cells']);ns['validate_one'](pt,deck,moves,cipher,states,mm,d);checks+=1
    dump('FAST_CHECK',dict(passed=True,pinned_native_comparisons=checks,eye_branches_per_layout_per_trim=30,known_key_plants=10,code=pin(ROOT/'scripts/fx1271_fast.cpp')))
    (G/'FAST_VERIFIED').write_text('PASS\n');clock('fast_census_check_complete',checks=checks)
if __name__=='__main__':run()
