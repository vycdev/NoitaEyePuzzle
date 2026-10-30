"""Pinned public-book measurement; no ciphertext inputs or generic discovery."""
from common490 import *
import re, subprocess
import numpy as np
CATALOG=ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json'
DATA_ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle')
def normalize(text,lang):
    m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
    if m:text=text[m.end():]
    m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
    if m:text=text[:m.start()]
    return re.sub('[^A-Z]+' if lang=='en' else '[^A-ZÄÖÅ]+',' ',text.upper()).strip()
def main():
    clock('stage3_natural_K_start');books=json.loads(CATALOG.read_text())['source']['books'];out=[]
    for b in books:
        clock('natural_book_'+str(b['book']))
        path=DATA_ROOT/b['path'];raw=path.read_bytes();p=pin(path)
        assert p['sha256']==b['sha256'] and p['bytes']==b['bytes'],'Public source pin mismatch'
        text=normalize(raw.decode('utf8'),b['language']);alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
        # Base31 input is injective over the 27/30 normalized characters.
        encoded=bytes(alphabet.index(x)+1 for x in text)
        src=GEN/f"book{b['book']}.bin";src.write_bytes(encoded);dst=GEN/f"book{b['book']}_K.json"
        subprocess.run([str(GEN/'natural490'),str(src),str(dst)],check=True)
        z=json.loads(dst.read_text());hist=np.array(z['histogram']);assert hist[0]==0 and hist.sum()==z['eligible_fork_pairs'] and hist.sum()>0
        out.append(dict(**b,pin=p,normalized_length=len(text),normalized_encoded_pin=pin(src),**z))
        save('NATURAL_K_CHECKPOINT.json',dict(books=out))
    langs={}
    for lang in ('en','fi'):
        bs=[b for b in out if b['language']==lang]
        probs=sum(np.array(b['histogram'],float)/b['eligible_fork_pairs'] for b in bs)/len(bs)
        # Truncated exposure: bin128 means K>=128, not an observed stop there.
        mean_exposure=float(probs@np.arange(129));stop_mass=float(probs[:128].sum());p=stop_mass/mean_exposure
        langs[lang]=dict(equal_book_mixture=probs.tolist(),mean_observed_exposure=mean_exposure,uncensored_stop_mass=stop_mass,geometric_MLE_stop=p,geometric_q=1-p,overflow_ge128=float(probs[128]),books=len(bs))
    save('NATURAL_K.json',dict(status='PASS',definition='All unordered pairs of positions in each normalized book with identical preceding10 characters and unequal current characters. Every true fork after any phrase of length>=10 occurs in this representation once. Spaces count as letters in the pinned27/30 alphabets. Overlapping occurrences retained. Positions require128 following characters; first aligned re-agreement gives K, K>=128 is right-censored. No cross-book comparisons.',sampling='Uniform book within language, then uniform eligible fork pair in that book. Independent K draws per global branch event. Empirical primary; geometric MLE is a duration-only diagnostic, not a natural source model.',books=out,languages=langs,catalog_pin=pin(CATALOG)))
    clock('stage3_natural_K_checkpoint')
if __name__=='__main__':main()
