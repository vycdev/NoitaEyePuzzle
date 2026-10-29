import sys,json,importlib.util
sys.dont_write_bytecode=True
root='/Users/vycdev/code/NoitaEyePuzzle/results/marathon19_covariant_forgetting_20261029'
sys.path.insert(0,root)
s=importlib.util.spec_from_file_location('physical309',root+'/physical.py'); m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
count=0
with open(sys.argv[1]) as f:
 for line in f:
  p=json.loads(line)
  if p['kind']=='original':
   p['id']=p['id']; count+=m.verify(p)
print(json.dumps({'originals_characters_independently_encoded_and_decoded':count}))
