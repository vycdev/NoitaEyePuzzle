print('790_PROSPECTIVE_PINS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
def main():
 clock('prospective_transitive_pins_before');p=B787/'generated/main/part0/keys0/pins.json';entry=next(x for x in read(P787/'GENERATED_MANIFEST.json')['files']if x['path']=='results/arc_family_20261031/generated/main/part0/keys0/pins.json');assert p.stat().st_size==entry['bytes']and sha(p)==entry['sha256'];values=read(p);by={x['path']:x['sha256']for x in values};assert next(x for x in values if x['path'].endswith('/keys787.cjs'))['sha256']==sha(P787/'keys787.cjs')
 save('PROSPECTIVE_LAW_PINS.json',dict(saved_key_constructor_receipt=dict(entry,absolute_path=str(p)),transitive_key_source_pins=values,base_recipe="TC.makeKey({m:16,level:3,c:.015673386,trial},A); Core.key('RA12',base,trial); machine740.key(K0/R_6_3/IRREG_R6_3,core,A,trial); adapter787.makekey(I_ARC)",scope='Metadata from authenticated saved keys only. No transitive vendor source was opened/imported, no constructor executed, no fresh seed/key allocated. This supplements the immutable prospective configuration; every named transitive byte must be verified before a later authorized construction.'))
 clock('prospective_transitive_pins_checkpoint',pinned_modules=len(values))
if __name__=='__main__':main()
