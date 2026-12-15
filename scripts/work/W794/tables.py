"""Check numeric transcription of the report tables against the receipts."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
NOTE = ROOT/'notes/work/WORK_W794.md'
OUT = ROOT/'results/work/W794'


def data(name):
    return json.loads((OUT/(name+'.json')).read_text())


def series(vals):
    return '/'.join(str(i) for i in vals)


def numeric(vals):
    return [int(i.replace(',','')) for i in vals]


def close(s,v):
    a = float(s.replace('−','-'))
    assert abs(a/v-1)<.005, (a,v)


def verify(key,v):
    r = [[item.strip() for item in row.split('|')[1:-1]] for row in NOTE.read_text().splitlines()
         if row.startswith('| '+key+' |')]
    ed = data('eyes')['decisions'][key]
    info = data('control_decisions')['cells'][key]
    order = (0,3,1,2)
    assert numeric(r[0][1].split(','))==info['medians'][:2]
    assert numeric(r[0][2:6])==[ed['p_num'][j] for j in order]
    assert int(r[0][6])==info['flags']['own']['flags'][0]
    assert r[0][7]==series(info['flags']['NC50']['flags'][:3])
    assert numeric(r[0][8].split(' / '))==[sum(v['cal']['retention']),v['cal']['keep_hist'][7]]
    for j,ref in enumerate(['N3','N772','labels','decks']):
        seq = info['flags'][ref]['flags']
        assert r[1][j+1]==series(seq[:3])+(', '+series(seq[3:]) if j<2 else ''),(key,ref,r[1][j+1],seq)
    for j,name in enumerate(['SD','U0','U1']):
        specs = [data('forks')['cells'][f'{key}/{i}']['D.'+name] for i in range(1,5)]
        want = (', '.join(f'{a:g} ({b})' for a,b,c in specs)
                if j<2 else ','.join(str(b) for a,b,c in specs))
        assert r[2][j+1]==want,(key,j,want)
    v = data('precision')['cells'][key]
    for j,t in enumerate(['MR0','MRZ0']):
        assert r[3][j+1]==series([v[t]['p_num'][a] or 'X' for a in order])
    assert int(r[3][3])==v['MRZ0']['control']['own']['rejected']
    assert numeric(r[3][4].split('/'))==v['MRZ0']['control']['NC50']['rejected'][:3]
    z = data('ceiling')['values']
    assert numeric(r[4][1:])==z['main'+key][0]+z['large'+key][0]
    lang,m = key[:2],key[-1]
    z = data('partition_'+lang)['cells']
    assert int(r[5][-1])==z[m+'-all']['possible'][2]
    for c,(label,a) in enumerate([('free',2),('last',2),('all',0),('all',2)],1):
        close(r[5][c],z[m+'-'+label]['lower'][a])
    z = data('condition_'+lang)['data']
    for i,reader in enumerate(['D.SD','D9.SD','D.U0','D.U1'],1):
        if reader=='D.U1' and m=='2':
            assert r[6][i]=='impossible'
            continue
        row = z[m+'-'+reader]
        a,b = r[6][i].split(' / ')
        close(a,row['mass'])
        close(b,row['conditional'][int(i in (1,3))])
    z = data('designer_'+lang)
    assert numeric(r[7][1].split(','))==z['maxima'][int(m)-2]
    close(r[7][2],z['ceiling'][int(m)-2])
    z = data('aware_'+key)['cells']['suffix']
    assert numeric(r[8][1:])==[z['total']['le_one_R']]+[z['raw'][col] for col in
                                                    ('n','le_one_R','also_le56_K')]
    z = data('forget_'+key)
    assert numeric(r[9][1:])==[z['minima'][j][1] for j in order]+z['any_and_wider']
    z = data('visible_'+key)
    close(r[10][1],z['mass'])
    for j,c in enumerate([0,4,2,5],2):
        if z['contributing'][c]<20:
            assert r[10][j]=='—'
        else:
            close(r[10][j],z['conditional'][c])
    assert len(r)==12
    f = data('focus_'+lang)[m]
    bound = data('sd_bound')['cells'][key]
    for j in (0,1):
        hits = f['contributing'][j]
        assert numeric(r[11][1+j*2].split('/'))==[hits,round(f['eff'][j])]
        value = r[11][2+j*2]
        if hits<20 or f['eff'][j]<500:
            assert value=='—'
        else:
            estimate,error = value.split(' ± ')
            close(estimate,f['prob'][j])
            close(error,f['se'][j])
        rhs,se = r[11][5+j].split(' ± ')
        close(rhs,bound['rhs'][j])
        close(se,bound['se'][j])


if __name__ == '__main__':
    for key,v in data('simulation')['cells'].items():
        verify(key,v)
    print('Compared 12 tables for all six cells.')
