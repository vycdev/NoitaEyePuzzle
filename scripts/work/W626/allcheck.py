from all import *
import flexcheck
flexcheck.clib=CDLL(str(TMP/'allcheck.dylib'))
scan('allcheck',flexcheck.check,True)
