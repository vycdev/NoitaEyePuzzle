from strong import *
import combinecheck
combinecheck.checklib=CDLL(str(TMP/'mask.dylib'))
drive('mask',combinecheck.replay)
