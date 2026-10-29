#!/usr/bin/env python3
from pipeline284 import interval,compare
from structure284 import graph
from lag284 import stats
assert interval([0,0,1,1])==[0,1]
assert len(compare({'k':1.0},{'k':1.0+1e-9}))==1 and not compare({'k':1.0},{'k':1.0+1e-9})[0]['failure']
assert compare({'k':1},{'k':2})[0]['failure']
assert compare({'k':1},{'k':1,'x':0})[0]['failure']=='missing key'
assert graph([[],[]],[],node_budget=0)['closures']['status']=='UNKNOWN'
assert graph([[],[]],[])['closures']['status']=='EXACT'
assert stats([[0],[0]])['E8_rational'] is None
print('PASS ties, exact/float difference comparator, schema gaps, UNKNOWN/EXACT closure, zero denominator')
