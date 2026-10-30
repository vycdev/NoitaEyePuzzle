"""Independent existential source test, including arbitrary missing cells."""
from itertools import permutations,product

def feasible(p, rows):
    a=p['a']; opens=[0]*9; k=0
    for i in range(9):
        for j in range(i+1,9):
            d=p['prefix'][k];k+=1;opens[i]=max(opens[i],d);opens[j]=max(opens[j],d)
            for t in range(d+1):
                x,y=rows[i][t],rows[j][t]
                if x is not None and y is not None and ((x==y)!=(t<d)):return False
    forks={t:ch for t,g,ch in p['forks']}
    choices={2:((0,1,2),),3:((3,),(5,)),4:((4,),),5:((6,),(7,),(8,))}
    for t in range(6):
        works=False
        for exempt in choices.get(t,((),)):
            seen={rows[i][t] for i in exempt if rows[i][t] is not None}
            if len(seen)>1:continue
            groups=forks.get(t,[])
            for base in range(a):
                for vals in permutations(range(a),len(groups)):
                    assigned={i:vals[j] for j,g in enumerate(groups) for i in g}
                    if all(rows[i][t] is None or i in exempt or t>opens[i] or rows[i][t]==assigned.get(i,base) for i in range(9)):
                        works=True;break
                if works:break
            if works:break
        if not works:return False
    for m in range(p['motif_min'],p['motif_max']+1):
        for s1,s2 in product(range(6,p['lengths'][1]-m-p['motif_offsets'][0]+1),range(6,p['lengths'][2]-m-p['motif_offsets'][1]+1)):
            for child in range(3):
                valid=True
                for k in range(m):
                    cells=((1,s1+k),(1,s1+p['motif_offsets'][0]+k),(2,s2+k),(2,s2+p['motif_offsets'][1]+k))
                    vals={rows[i][t] for i,t in cells if (i,t)!=(child,6) and rows[i][t] is not None}
                    if len(vals)>1:valid=False;break
                if valid:return True
    return False
