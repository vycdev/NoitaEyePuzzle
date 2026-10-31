import ast,pathlib
p=pathlib.Path(__file__).resolve().parent
for f in sorted(p.glob('*.py')):ast.parse(f.read_text());print(f.name,flush=True)
