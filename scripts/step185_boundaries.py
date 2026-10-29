import collections,json,pathlib,step185_counter as d
P=pathlib.Path('results/self_window_encoder_screen_20261029'); checks={}
pattern=[i*3%83 for i in range(23)]+[3,6,9]
a=[(i*17+2)%83 for i in range(100)];a[25:51]=pattern;a[60:86]=[(x+30)%83 for x in pattern]
def sw(x,cut=0):return d.fast_windows(x,x,cut,cut,35)
h=sw(a); checks['unlinked_copy']=any(w[0]==25 and w[1]==60 and w[2]>=26 for w in h)
literal=a.copy();literal[60:86]=literal[25:51];checks['literal_copy_rejected']=not any(w[0]==25 and w[1]==60 for w in sw(literal))
left=a.copy();left[24]=4;left[59]=34;checks['left_extension']=not any(w[0]==25 for w in sw(left)) and any(w[0]==24 for w in sw(left))
checks['cut_boundary']=not any(w[0]<26 for w in sw(a,26)) and sw(a,26)==sorted(d.windows(a,a,26,26,35))
over=[(i*11+3)%83 for i in range(72)];over[10:22]=[0,1,2,3,4,5,6,7,8,0,1,2]
for i in range(12,38):over[10+i]=(over[10+i-12]+30)%83
ow=d.fast_windows(over,over,0,0,12);checks['overlap']=any(w[0]==10 and w[2]>=26 for w in ow) and ow==sorted(d.windows(over,over,0,0,12))
# A bridge body supplies a 26-position core; self-window fringe remains disconnected.
b0=[(i*19+7)%83 for i in range(105)];pat=[(i*7+1)%83 for i in range(26)]+[8,15,22,29];b0[20:50]=pat;b0[60:90]=[(x+30)%83 for x in pat]
b1=[(x+55)%83 for x in pat[2:28]]
ws=d.fast_scan([b0,b1],d.cuts_for([b0,b1]));checks['implied_core_with_fringe']=any(w[0]==0 and w[1]==40 and 0<w[7]<w[4] for w in ws)
# Recheck protected cross passages, cuts and position-by-position cross graphs in 32 pairs.
verified=0
for seed in range(32):
 pat=[(i*7+seed)%83 for i in range(23)]+[(7+seed)%83,(14+seed)%83,(21+seed)%83]
 body=[(i*13+seed)%83 for i in range(100)];body[25:51]=pat;body[60:86]=[(x+30)%83 for x in pat];other=[[((j+20)*5)%83]*100 for j in range(8)];b=[body]+other;c=[body.copy()]+[x.copy() for x in other];c[0][60:86]=reversed(c[0][60:86]);cuts=d.cuts_for(b);assert cuts==d.cuts_for(c)
 for i in range(9):
  for j in range(i+1,9):assert d.fast_windows(b[i],b[j],cuts[i],cuts[j])==d.fast_windows(c[i],c[j],cuts[i],cuts[j])
 verified+=1
checks['paired_cross_passages_and_cuts']=verified==32
(P/'BOUNDARY_CHECKS.json').write_text(json.dumps({'checks':checks,'cross_graph_pairs_verified':verified,'bridge_self_windows':ws},indent=2)+'\n');print(json.dumps(checks));assert all(checks.values())
