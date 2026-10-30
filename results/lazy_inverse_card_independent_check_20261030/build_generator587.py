"""Extract public RNG/source generator rules, with independent physical replay."""
import ast
from pathlib import Path
root=Path('/Users/vycdev/code/NoitaEyePuzzle/results/differential_crib_solver_20261029/model.py')
tree=ast.parse(root.read_text())
keep={'rng','params','make_key','canonical','lcp','tree','observations','source','plant'}
constants={'NS','LENGTHS','PREFIX','ORIGINAL_FORKS','C'}
parts=['import hashlib,itertools,json,math,random\n']
for node in tree.body:
    if isinstance(node,ast.FunctionDef) and node.name in keep:
        parts.append(ast.unparse(node)+'\n')
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants for t in node.targets):
        parts.append(ast.unparse(node)+'\n')
parts.append('''\ndef encode(key,bodies):
    result=[]
    for body in bodies:
        deck=list(range(key['n'])); out=[]
        for letter in body:
            out.append(deck[key['read'][letter]])
            deck=[deck[z] for z in key['actions'][letter]]
        result.append(out)
    return result

def decode(key,cipher):
    result=[]
    for body in cipher:
        deck=list(range(key['n'])); out=[]
        for card in body:
            bank=[deck[x] for x in key['read']]
            if card not in bank: return None
            letter=bank.index(card); out.append(letter)
            deck=[deck[z] for z in key['actions'][letter]]
        result.append(out)
    return result
''')
Path(__file__).with_name('generator587.py').write_text('\n'.join(parts))
