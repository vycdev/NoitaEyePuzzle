"""Recount the saved K0 control with actual map legality and its separate decoder."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from controls874 import *
def run():
    data=read(D/'CONTROLS.json');case=next(c for c in data['cases'] if c['case']=='K0_action_packet');row=case['row'];path=pathlib.Path(row['output_pin']['path']);truth=read(G/'answers'/'control_K0.json');k=truth['K0_key']
    it=iter(path.with_suffix('.txt').read_text().split());n=int(next(it));A=int(next(it));B=int(next(it));next(it);next(it);readsites=[int(next(it)) for _ in range(A)];deck=[int(next(it)) for _ in range(n)];T=[int(next(it)) for _ in range(n*A)];cipher=[]
    for _ in range(B):cipher.append([int(next(it)) for _ in range(int(next(it)))])
    decoder=load('decoder870_check',ROOT/'results/k0_arc_bridge_20261102/decoder870.py');decoded=[decoder.decode(c,k)[0] for c in cipher];assert decoded==truth['source']['pt']
    p=dict(id='control_K0',N=n,A=A,D=deck,read=readsites,cipher=cipher,outdomain=True,source_book=truth['source']['book'],source_language='en')
    item=dict(p=p,config='PEL',options=dict(eq=detector(cipher)['eq'],model=model_for(p)));errors=audit(item);assert errors and all(e.startswith('out-of-domain source action maps') for e in errors)
    assert verdict([row],errors=errors)=='FAILED_CONTROL' and not row['pass'] and not row['readable']
    write(D/'CONTROL_SUPPLEMENT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),independently_decoded_characters=sum(map(len,decoded)),errors=errors,final_label='FAILED_CONTROL',original_control_label_unchanged=True,qualification='Late explicit map-legality and decoder recount replaces recognition of the declared K0 source tag; no solver input, selected value or main rule changed.'))
if __name__=='__main__':run()
