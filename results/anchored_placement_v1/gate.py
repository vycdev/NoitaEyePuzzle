"""Necessary literal placements outside a source span already matched by DFS.

The middle body[left+1:right] is assumed matched to text[lo:hi]. Assigned
units remain literal in both halves. Each unassigned occurrence may have an
independent width1..max_width and arbitrary contents. No file access.
"""
from bisect import bisect_left,bisect_right

def half_possible(labels, boundary, text_length, index, key, width, direction):
    live=[boundary]
    gap=0
    for label in labels:
        if label not in key:
            gap+=1
            continue
        unit=key[label];size=len(unit);positions=index.get(unit,())
        if not positions:return False
        intervals=[]
        for p in live:
            a,b=(p+gap,p+width*gap) if direction==1 else (p-width*gap-size,p-gap-size)
            if intervals and a<=intervals[-1][1]+1:
                intervals[-1][1]=max(intervals[-1][1],b)
            else:intervals.append([a,b])
        following=[]
        for a,b in intervals:
            start=bisect_left(positions,a);end=bisect_right(positions,b,start)
            if direction==1:following.extend(p+size for p in positions[start:end])
            else:following.extend(positions[start:end])
        if not following:return False
        live=following;gap=0
    return live[0]+gap<=text_length if direction==1 else live[-1]-gap>=0

def anchored_possible(body, text_length, index, key, left, right, lo, hi, max_width=3):
    if not (-1<=left<right<=len(body) and 0<=lo<=hi<=text_length):return False
    if any(not isinstance(v,str) or not 1<=len(v)<=max_width for v in key.values()):return False
    if lo<left+1 or text_length-hi<len(body)-right:return False
    return (half_possible(reversed(body[:left+1]),lo,text_length,index,key,max_width,-1)
            and half_possible(body[right:],hi,text_length,index,key,max_width,1))
