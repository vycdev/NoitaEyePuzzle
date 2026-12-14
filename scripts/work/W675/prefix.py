"""Physical certificate of failed prefixes, reconstructed from source schedules."""
import screen as s
import replay as r
import legal

def check(tag,read,actions,d,ct,want):
    trial=r.decode(read,actions,d,ct)
    assert trial[0]==want and not trial[4]
    paths=r.decode(read,actions,d,ct[:want])[4]
    assert paths
    rows=[]
    for p in paths:
        deck=d
        emitted=[]
        for a in p:
            emitted.append(deck[read[a]])
            deck=[deck[j] for j in actions[a]]
        assert emitted==list(ct[:want])
        slots=[deck[i] for i in read]
        assert ct[want] not in slots
        rows.append(dict(actions=list(p),emitted=emitted,next_required=ct[want],available=slots))
    return dict(tag=tag,depth=want,paths=rows)

def witnesses():
    data,_=r.inputs()
    out=[]
    # Primary, first maximum.
    for (name,book,kind),read,actions in r.banks():
        if (name,book,kind)==('B.add.1','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ','Q_blue'):
            out.append(check('primary W2 D skip blue',read,actions,r.D,data[3][1:],8))
            break
    # F1 strided before inverse rows. 5 is W3, skip, D.
    for tag,state in r.schedules():
        if tag=='H.y.0':
            actions=[]
            for j in range(27):
                q=r.shuffled(state(j,j*82))
                actions.append([q.index(v) for v in range(83)])
            out.append(check('timing W3 D skip scatter',[(47+79*j)%83 for j in range(27)],
                             actions,r.D,data[5][1:],18))
            break
    # F2 cut from identity, index 67 = 36+27+4 = East3.
    d=r.X[data[4][0]:]+r.X[:data[4][0]]
    for tag,state in r.schedules():
        if tag=='B.y.1':
            draw=legal.Draws(tag,state)
            qs=legal.held(draw,27,'complement')
            out.append(check('legal E3 I cut complement',[q[0] for q in qs],qs,d,data[4][1:],10))
            break
    # F4 reverse slice beginning at c88, D cut by 54. Reconstruct the
    # common shuffle and all active single swaps using jump-ahead.
    for tag,state in r.schedules():
        if tag=='H.add.0':
            draw=legal.Draws(tag,state)
            read,bases=legal.shared(draw,30,1,False)
            actions=legal.hybrid(draw,read,bases[0],'swap1',False)
            out.append(check('window E1 c88 reverse D cut54',read,actions,
                             r.D[54:]+r.D[:54],data[0][88:24:-1],18))
            break
    assert len(out)==4
    s.save('prefix_checks',out)
    print([(w['tag'],w['depth'],len(w['paths'])) for w in out])

if __name__=='__main__':
    witnesses()
