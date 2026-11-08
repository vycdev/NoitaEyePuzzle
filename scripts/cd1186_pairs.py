"""Supplementary per-body-pair bands on the original sealed synthetic draws."""
from cd1186_profile import *
def main():
 clock('pair_bands_before');out={};geometry=None
 for fi,f in enumerate(FAMILIES):
  out[f]={}
  for li,lang in enumerate(('EN','FI')):
   old=read(G/f'outputs/profile_{f}_{lang}.json')['features'];samples=[];keys=None
   for z in range(200):
    seed=1186600000+10000*fi+1000*li+z;pt,_=source_packet(lang,seed);ct=encode_profile(pt,f,seed+9000000);s=statistic(ct);assert features(s)==old[z];keys=sorted(s['body_pair']);geometry={k:s['body_pair'][k][1]for k in keys};samples.append([s['body_pair'][k][0]for k in keys])
   a=np.array(samples);out[f][lang]={k:band(a[:,j])for j,k in enumerate(keys)};write(G/f'outputs/pairs_{f}_{lang}.json',dict(pairs=keys,samples=samples))
 write(R/'PAIR_BANDS1186.json',dict(bands=out,denominators=geometry,replicates=200,source='Same original main family/language seeds; exact aggregate feature-vector equality checked on every regenerated packet.',scope='Supplementary descriptive per-pair marginal bands. No new independent draws, classifier feature change, selected threshold or multiplicity-corrected exclusion claim.'))
 clock('pair_bands_complete')
if __name__=='__main__':main()
