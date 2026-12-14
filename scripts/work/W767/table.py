import json, sys
pre = json.load(open('pre.json')); eye = json.load(open('eye_main.json'))
NAME = {'W679:U0':'U0 static','W679:U1':'U1 swap 0,r','W679:U2':'U2 move to front','W679:U3':'U3 move to back','W679:U4':'U4 cut at r','W679:U5':'U5 cut after r',
'W679:U6':'U6 swap r,r+1','W679:U7':'U7 swap r,82','W679:U8':'U8 rotate 1','W679:U9':'U9 gather D','W679:U10':'U10 swap 0,r + gather D','W679:U11':'U11 swap 0,r + gather N',
'W679:U12':'U12 swap r,stream','W679:U13':'U13 gather N','W679:U14':'U14 row r gather','W679:U15':'U15 swap 0,r + row r','W679:U16':'U16 swap r,D[r]','W679:U17':'U17 rotate 1 + swap r,D[r]',
'M:U0':'M U0','M:U1':'M U1','RT':'RT','RTH':'RTH','NC50':'NC50','NC100':'NC100','SD0':'SD0 (control)','ROT':'ROT (control)'}
def rg(t, f='%.2f'):
    if t is None: return 'n/a'
    a, b = t
    return (f % a) if abs(a-b) < 1e-9 or (f % a) == (f % b) else (f % a) + '–' + (f % b)
print('| law | ≤4 k=1 | ≤4 k=4 | median X4 k=1 / k=4 | run≥13 k=1 / k=4 | σ moves k=1 / k=4 | exact merge k=4 | redrawn for doubles | corrected p | verdict | card count G (point) |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
for law, d in pre['descriptive'].items():
    e = eye['laws'][law]
    m1 = '/'.join(d['median_X4_k1']).replace('.0',''); m4 = '/'.join(d['median_X4_k4']).replace('.0','')
    cc = ('%.2g (%.2g)' % (e['card_count_G'], e['card_count_point'])) if law in ('W679:U6','W679:U16','W679:U17','RT','RTH','NC50','NC100','W679:U2','W679:U3') else '–'
    print('| %s | %s | %s | %s / %s | %s / %s | %s / %s | %s | %s | %.2g | %s | %s |' % (NAME[law], rg(d['le4_k1']), rg(d['le4_k4']), m1, m4, rg(d['run13_k1']), rg(d['run13_k4']),
        rg(d['moved_k1'], '%.1f'), rg(d['moved_k4'], '%.1f'), rg(d['merged_k4'], '%.3f'), rg(d['redraw_share'], '%.2f'), e['corrected_p'], e['verdict'], cc))
