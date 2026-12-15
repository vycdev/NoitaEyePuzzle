"""Re-use the direct certificate with the other possible fourth stretch."""
import four
import json
from itertools import product
from time import process_time

if __name__=='__main__':
    tic=process_time()
    four.given[0]=four.required[0]=(0,57,2,69,17)
    four.L=57
    g=four.inputs()
    cells=[four.run(g,*c) for c in product([9,82,83],[1,3],[False,True])]
    print('Paths per cell',cells[0]['paths'],'last clock per cell',[d['last'] for d in cells])
    with open('results/work/W800/four_alt.json','w') as f:
        json.dump(dict(given=four.given,required=four.required,cells=cells,cpu=process_time()-tic),f,indent=1)
        f.write('\n')
