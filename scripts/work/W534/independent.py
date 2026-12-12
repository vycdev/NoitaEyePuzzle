"""Generate new calibration and in-domain / transfer cohorts."""
import time
from packets import LANG, ARMS, parameters, collect, save


def main():
    start = time.perf_counter()
    cells,labels = {},{}
    for lang in LANG:
        texts,par = parameters(lang)
        for group in ('cal','same','later'):
            block = texts[14:] if group=='later' else texts[:14]
            for arm in (('packet',) if group=='cal' else ARMS):
                tag = f'{lang}-independent-{group}-{arm}'
                labels[tag] = []
                cells[tag] = collect(lang,tag,arm,block,par,4096 if group=='cal' else 2048,labels[tag])
                print(tag,cells[tag]['attempts'],flush=True)
    save('independent',dict(cells=cells,labels=labels,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
