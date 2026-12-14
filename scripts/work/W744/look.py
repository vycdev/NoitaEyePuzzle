import os,sys
os.environ["W720_IN"]=os.path.join(os.path.dirname(os.path.abspath(__file__)),"w735","in")
sys.path.insert(0,"W720"); sys.path.insert(0,"w735")
import w735lib as W
L=W.L
w=L.load_wires(); dk=L.decks()
for (p,q,hi) in [(0,1,52),(6,8,42),(0,2,28),(6,7,24)]:
    print(W.PANELS[p],W.PANELS[q])
    print(" c :", " ".join(f"{c:3d}" for c in range(1,hi)))
    print(" eq:", " ".join("  ." if w[p][c]==w[q][c] else "  X" for c in range(1,hi)))
    for b in ("D9","D"):
        for st in (1,3):
            fp=W.first_prev(dk[b],st)
            yp=W.sd_trace(dk[b],w[p][st:],fp); yq=W.sd_trace(dk[b],w[q][st:],fp)
            print(f" {b}c{st}:", " "*(4*(st-1))+" ".join("  =" if yp[c-st]==yq[c-st] else "  x" for c in range(st,hi)))
