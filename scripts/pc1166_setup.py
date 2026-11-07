from pc1166_common import *
import shutil

def setup():
    # Copy only already-public readability training and immutable table; verify.
    expected=read(ROOT/'results/pbank2_1160_20261107/READABILITY1160.json');training=[]
    for bid,ep in zip([11,84],expected['training']):
        src=ROOT/f'generated/pb1160/books/TRAIN{bid}.txt';assert pin(src)['sha256']==ep['sha256'];dest=G/f'books/TRAIN{bid}.txt';shutil.copyfile(src,dest);training.append(pin(dest))
    from pc1166_readability import model,features,independent_features
    model();assert pin(G/'lm27.npy')['sha256']==expected['table']['sha256']
    write(R/'READABILITY1166.json',dict(status='PASS',training=training,table=pin(G/'lm27.npy'),rule_sha256=expected['rule_sha256'],report_only=True))
    write(R/'ALGEBRA_PIN1166.json',dict(algebra=pin(ROOT/'results/pbank2_1160_20261107/ALGEBRA1160.json'),copied_encoder=pin(ROOT/'scripts/pc1166_model.py'),copied_phase=pin(ROOT/'scripts/pc1166_legacy.py'),equations='z=B[a]+K[p] mod83; openingp=tmod49;body49/50p0; thereafter named ranks prev1+2prev2 or xor. R2translation gaugeB0=0.'))
if __name__=='__main__':setup()
