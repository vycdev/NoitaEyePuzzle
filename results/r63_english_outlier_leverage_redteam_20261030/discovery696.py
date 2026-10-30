"""Literal maximal bijective-window discovery, half-open endpoint coordinates."""
def discover(S):
    cuts=[]
    for i,a in enumerate(S):
        lengths=[]
        for j,b in enumerate(S):
            if i==j:continue
            n=0
            while n<min(len(a),len(b)) and a[n]==b[n]:n+=1
            lengths.append(n)
        cuts.append(max(lengths,default=0))
    out=[]
    for i in range(len(S)):
      for j in range(i+1,len(S)):
       a,b=S[i],S[j]
       for shift in range(1-len(a),len(b)):
        lower=max(cuts[i],cuts[j]-shift,0,-shift);upper=min(len(a),len(b)-shift)
        prior=-1
        for start in range(lower,max(lower,upper-23)):
            forward={};reverse={};end=start;equal=0
            while end<upper:
                x,y=a[end],b[end+shift]
                if x in forward and forward[x]!=y or y in reverse and reverse[y]!=x:break
                forward[x]=y;reverse[y]=x;equal+=x==y;end+=1
            length=end-start
            if end!=prior and length>=24 and equal*4<=length and length-len(forward)>=3:
                out.append({'i':i,'j':j,'start':start,'end':end,'other_start':start+shift,'other_end':end+shift,'offset':shift,'length':length,'strength':length-len(forward),'distinct':len(forward),'literal_equalities':equal,'arrows':[list(x) for x in sorted(forward.items())]})
            prior=end
    return out
