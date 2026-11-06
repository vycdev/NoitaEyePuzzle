"""Create the task-owned ignored bulk root before reproduction commands."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'generated/bf1092'
root.mkdir(parents=True,exist_ok=True)
p=root/'.gitignore'
if p.exists():assert p.read_text()=='*\n'
else:p.write_text('*\n')
print('Step1092 bulk root is ignored locally; no shared ignore file changed.')
