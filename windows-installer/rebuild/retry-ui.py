from pathlib import Path
import subprocess,os,json,time,sys
root=Path.cwd();v=root/'validation';env=dict(os.environ,CI='1',SF_TEST_NO_NETWORK='1',SF_NO_UPDATE='1',SDL_VIDEODRIVER='offscreen',LIBGL_ALWAYS_SOFTWARE='1',LP_NUM_THREADS='2',SF_THREADS='2')
f=v/'retry-ui-results.json';results=json.loads(f.read_text()) if f.exists() else []
for name in sys.argv[1:]:
 d=v/'ui'/name;d.mkdir(exist_ok=True,parents=True);start=time.monotonic()
 r=subprocess.run([str(root/'release/native/sculptforge'),'--ui-test',str(root/'sf/tests/ui'/(name+'.sfui')),'--ui-out',str(d/'shots')],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
 (d/'result.log').write_bytes(r.stdout);record={'name':name,'exit':r.returncode,'seconds':round(time.monotonic()-start,2)};results=[x for x in results if x['name']!=name]+[record];f.write_text(json.dumps(results,indent=2));print(record,flush=True)
 print(r.stdout.decode(errors='replace')[-1500:],flush=True)
