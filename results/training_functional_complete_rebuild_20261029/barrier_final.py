import itertools as it, json, hashlib, tempfile
from pathlib import Path
from primitives import *
from validators import *
from finalizer import finish
from barrier import enc

def main():
    p=list(it.permutations(range(3))); tests=0
    # Two readers, two action letters and every initial paired deck; compare
    # with independent state traversal until fixed point.
    for x,y in it.product(p,repeat=2):
      for a,b,c,d in it.product(p,repeat=4):
        todo=[(x,y)]; seen={(x,y)}; ok=True
        for l,r in todo:
          if any(l[i]!=r[i] for i in (0,1)): ok=False; break
          for aa,bb in ((a,c),(b,d)):
            z=(tuple(l[aa[i]] for i in range(3)),tuple(r[bb[i]] for i in range(3)))
            if z not in seen: seen.add(z); todo.append(z)
        assert equivalent(x,[a,b],y,[c,d],(0,1))==ok
        tests+=1
    s=(1,2,3,0); f=((0,1),(1,2)); reader=0
    layers,free,sel,choices=alternatives(s,f,set(range(4)),reader,(0,2))
    assert not free and sel is None and len(choices)==1
    assert len({action(s,((0,1),(0,1))),action(s,((2,3),(2,3)))})==1
    assert closure((0,),[[(0,1,2,3)]])=={0}
    assert closure((0,),[[(1,2,3,0)]])==set(range(4))
    deck=tuple(range(3)); u=(1,2,0); ident=tuple(range(3))
    assert menu_check(deck,[u],(0,),[(0,)],[(deck,[ident])])
    assert not menu_check(deck,[u],(0,),[(0,0)],[(deck,[ident])])
    # This is a late distinction after a one-output matching prefix.
    assert enc(deck,[u],(0,),(0,))==enc(deck,[ident],(0,),(0,))
    assert enc(deck,[u],(0,),(0,0))!=enc(deck,[ident],(0,),(0,0))
    with tempfile.TemporaryDirectory(dir='results/training_functional_complete_rebuild_20261029/generated') as d:
      path=Path(d)/'record.json'; raw=b'{"ok":true}'; digest=hashlib.sha256(raw).hexdigest()
      assert finish(path,digest,lambda x:(True,True,True))=='BLOCKED_INPUT'
      for value in (raw[:-1],b'{"ok":false}'):
        path.write_bytes(value); assert finish(path,digest,lambda x:(True,True,True))=='BLOCKED_INPUT'
      path.write_bytes(raw)
      assert finish(path,digest,lambda x:(True,True,True))=='PASS'
      assert finish(path,digest,lambda x:(True,True,False))=='UNKNOWN'
      assert finish(path,digest,lambda x:(False,True,True))=='DISCREPANCY'
    print(json.dumps({'paired_state_two_reader_two_letter':tests,'no_free_duplicate_full_deficient_late_menu':'PASS','file_and_finalizer':'PASS','status':'PARTIAL','remaining':'complete real census/export validators, all targeted fixtures, and independent cross-check of all-word equivalence on every N=3 class'},indent=2))
if __name__=='__main__': main()
