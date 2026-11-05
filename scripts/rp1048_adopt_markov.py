from rp1048_common import *
clock('stage1_adopt_repaired_markov')
repair=read(R/'MARKOV_REPAIR1048.json');old=read(R/'LETTER_MODELS1048.json');models=repair['models']
for a in [27,30]:
 mm=models[str(a)];mm.update(books=old[str(a)]['books'],letters=old[str(a)]['letters'])
 vals=[*mm['probabilities'],mm['classes'],*mm['groups'],*(v for row in mm['B']for v in row)];(G/f'model_A{a}.txt').write_text(' '.join(map(str,vals))+'\n')
write(R/'LETTER_MODELS1048.json',models)
spec=read(R/'STAT_SPEC1048.json');spec.update(prediction='Exact stationary row-tied first-order letter Markov chain, tracking last-letter class and just-emitted card position; emit/update before next possible return;135steps;same geometry/likelihood/binning. Calibration-only repair replaces failed unigram. SeeMARKOV_REPAIR1048 for all attempted models; tolerances unchanged.',model_repair=pin(R/'MARKOV_REPAIR1048.json'));write(R/'STAT_SPEC1048.json',spec)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/rp1048_predict.cpp'),'-framework','Accelerate','-o',str(G/'predict')],check=True)
build=read(R/'BUILD1048.json');build.update(binary=pin(G/'predict'),source=pin(ROOT/'scripts/rp1048_predict.cpp'),model='row-tiedfirstorderMarkov');write(R/'BUILD1048.json',build)
