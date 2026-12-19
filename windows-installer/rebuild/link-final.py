from pathlib import Path
import subprocess,re,struct,json,sys
root=Path.cwd();kind=sys.argv[1];d=root/'release'/kind;d.mkdir(parents=True,exist_ok=True)
targets=sys.argv[2:] or ['sculptforge','sculptforge-cli']+(['sculptforge_tests'] if kind=='native' else [])
results=[]
for t in targets:
 s=subprocess.check_output(['bash','run-env.sh','ninja','-C',kind,'-t','commands',t],text=True).strip().splitlines()[-1]
 old=t+('.exe' if kind=='windows' else '');p=d/old
 s,n=re.subn(r'(?<!\S)-o\s+"?'+re.escape(old)+r'"?(?=\s)',lambda _: '-o "'+str(p)+'"',s,count=1)
 if n!=1:raise RuntimeError('Output not found: '+s)
 r=subprocess.run(s,shell=True,cwd=root/kind,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);Path(kind+'-'+t+'-link.log').write_bytes(r.stdout)
 if r.returncode:raise RuntimeError(r.stdout.decode(errors='replace'))
 p.chmod(0o755);b=p.read_bytes()
 if kind=='native':
  assert b[:4]==b'\x7fELF';off=struct.unpack_from('<Q',b,40)[0];size,count=struct.unpack_from('<HH',b,58);assert off+size*count<=len(b)
 else:
  assert b[:2]==b'MZ';off=struct.unpack_from('<I',b,60)[0];assert b[off:off+4]==b'PE\0\0';assert struct.unpack_from('<H',b,off+4)[0]==0x8664
 results.append({'path':str(p.relative_to(root)),'size':len(b),'format':'ELF64' if kind=='native' else 'PE64 AMD64'})
 print('linked',p,len(b),flush=True)
Path(kind+'-binary-checks.json').write_text(json.dumps(results,indent=2))
