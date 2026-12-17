"""Run all final instruction-level test entry points; preserve logs and exit status."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parent
logs=root/'logs';logs.mkdir(exist_ok=True)
status=[]
for test in sorted(root.glob('test*.py')):
 with (logs/(test.name+'.log')).open('w') as log:
  rc=subprocess.run([sys.executable,test.name],cwd=root,stdout=log,stderr=subprocess.STDOUT).returncode
 status.append(f'{test.name} {rc}');print(status[-1],flush=True)
(root/'test_status.txt').write_text('\n'.join(status)+'\n')
raise SystemExit(any(not s.endswith(' 0') for s in status))
