"""Own original packet to scientific value pipeline, no Eye input."""
import math
from coordinates696 import dense,sparse
from floors696 import evaluate,lags,corner
from consumer696 import validate_pairs

def score(packet,coord=dense,secondary=sparse,floor=evaluate,lagger=lags):
    S,H=packet['S'],packet['H']
    a=coord(S,H);b=secondary(S,H)
    if a!=b:raise ValueError('coordinate routes disagree')
    f=floor(S,H);hits,opps=lagger(S);selected=corner(f,hits,opps)
    return {'C6_num':a['C6_num'],'C6_den':a['C6_den'],'C6':a['C6_num']/a['C6_den'] if a['C6_den'] else None,'EW_bc':a['EW_bc'],'floor':f,'lags':hits,'opportunities':opps,'corner':selected}

def block(packets,coord=dense,secondary=sparse,floor=evaluate,lagger=lags):
    validate_pairs(packets); result={}
    for p in packets:result[p['id']]=score(p,coord,secondary,floor,lagger)
    return result

def compare_saved(actual,saved):
    for n in ('C6','EW_bc'):
        a,b=actual[n],saved[n]
        if (a is None)!=(b is None) or (a is not None and not math.isclose(a,b,rel_tol=0,abs_tol=1e-10)):raise ValueError('coordinate '+n)
    if actual['lags']!=saved['lag_counts'] or actual['opportunities']!=saved['opportunities']:raise ValueError('lag or opportunities')
    if actual['corner']!=saved['group_corner']:raise ValueError('corner')
    for n in ('passages','extras','noncommuting','triangle_agreements','triangle_failures','hits','joint'):
        if actual['floor'][n]!=saved[n]:raise ValueError('floor '+n)
    a=actual['floor'];status=saved['closure_status']
    if a['closure_status']=='UNKNOWN' or status=='UNKNOWN':
        if a['closure_status']!=status:raise ValueError('closure unknown')
    elif a['closure_status']=='EXACT' or status=='EXACT':
        if a['closure_status']!=status or a['closures']!=saved['closures']:raise ValueError('closure exact')
    elif a['closures']<69 or saved['closures']<69:raise ValueError('closure lower bound')

def process(paired_packets,books,directory,block_fn=block,weight_fn=None,reducer=None,renderer=None):
    from consumer696 import report,save_report,weights,place,markdown
    blocks=[]
    for pair in paired_packets:
        checked=block_fn(pair)
        first=pair[0]
        entry={'trial':first['trial'],'language':first['language'],'book':first['book']['id']}
        for arm,feature in (('R_6_3','C6'),('K0','EW_bc')):
            entry[arm]={'value':checked[arm][feature],'corner':checked[arm]['corner']}
        blocks.append(entry)
    result=report(blocks,books,weight_fn or weights,reducer or place)
    save_report(result,directory,renderer or markdown)
    return blocks,result
