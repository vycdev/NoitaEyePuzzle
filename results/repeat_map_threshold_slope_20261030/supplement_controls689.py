import json,pathlib
import analysis689 as a
D=pathlib.Path(__file__).resolve().parent
# Real wrong-rounding mutation applied to a realizable R=J+M state.
p=95;x=(345,105,240);assert x[0]==x[1]+x[2]
right=all(z>=q for z,q in zip(x,a.T[p]));wrong=all(z>=p*q//100 for z,q in zip(x,(363,111,252)))
assert not right and wrong
# Significant digits retain tiny positive p values; fixed decimals previously rounded them to zero.
tiny=2.0**-90;assert round(tiny,12)==0 and float(format(tiny,'.10g'))>0
(D/'SUPPLEMENT_CONTROLS.json').write_text(json.dumps({'status':'PASS','wrong_rounding_real_event_mutation':{'p':p,'RJM':x,'correct':right,'mutant':wrong},'small_p_presentation':{'raw':tiny,'old_12_decimal':round(tiny,12),'new_10_significant_digits':float(format(tiny,'.10g'))},'purpose':'presentation and missing explicit mutation fixture; frozen analysis and event code unchanged'},indent=2)+'\n')
