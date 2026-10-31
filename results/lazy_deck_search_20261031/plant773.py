"""Report-only/evaluator process. Never imported by cold search."""
from common773 import *
model=load('model773',OLD/'generated/code/model518.py')
def truth(tag):
 p=packet(tag)['params'];pk,ans=model.plant(p,tag);assert pk['ciphertext']==packet(tag)['ciphertext'];return ans
