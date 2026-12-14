"""Independent W635 packet, M, graph and assignment replay, all five arms."""
from base import *
check.OUT=TMP
for lang in ('EN','FI'):
    books=check.w.corpus(lang),lit.dictionary(lang)
    for tag in CELLS:
        if tag.startswith(lang):
            check.check(tag,books)
            save('verify-'+tag,load(TMP/('check-'+tag+'.json')))
