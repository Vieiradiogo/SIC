import os,subprocess,time,urllib.request
from pathlib import Path
import sys, shutil
R=Path(__file__).resolve().parents[1];W=R/'runtime';W.mkdir(exist_ok=True);V=R/'.venv/bin/python'
(W/'mongo-final').mkdir(exist_ok=True)
import secrets
os.environ.update(JWT_SECRET=secrets.token_hex(32), REGISTRATIONS_URL='http://127.0.0.1:3403', USERS_URL='http://127.0.0.1:3401', EVENTS_URL='http://127.0.0.1:3402',NOTIFICATIONS_URL='http://127.0.0.1:3404')
procs=[];logs=[]
def launch(name,cmd,cwd=R,env=None):
 f=(W/f'{name}.log').open('w');logs.append(f)
 p=subprocess.Popen(cmd,cwd=cwd,env={**os.environ,**(env or {})},stdout=f,stderr=subprocess.STDOUT);procs.append(p)
 return p
def ready(url):
 for _ in range(400):
  try:
   with urllib.request.urlopen(url,timeout=.5) as r:
    if r.status==200:return
  except Exception:time.sleep(.15)
 raise RuntimeError(f'Não arrancou: {url}')
try:
 import socket
 for port in [27029,3401,3402,3403,3404,8480]:
  with socket.socket() as sock:
   sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
   sock.bind(('127.0.0.1',port))
 launch('mongo',['mongod','--dbpath',str(W/'mongo-final'),'--bind_ip','127.0.0.1','--port','27029','--quiet'])
 for name,port in [('users',3401),('events',3402),('registrations',3403)]:
  launch(name,['node',f'services/{name}/src/server.js'],env={'PORT':str(port),'MONGO_URL':f'mongodb://127.0.0.1:27029/campus_test_{name}'})
  ready(f'http://127.0.0.1:{port}/api/{name}/health')
 def notify():
  return launch('notifications',[str(V),'-m','uvicorn','app.main:app','--host','127.0.0.1','--port','3404'],cwd=R/'services/notifications',env={'DATABASE_URL':'sqlite:///'+str(W/'final.db')})
 inbox=notify()
 ready('http://127.0.0.1:3404/api/notifications/health')
 conf=(R/'gateway/nginx.conf').read_text().replace('listen 8080;', 'listen 127.0.0.1:8480;')
 for name,port in [('users',3401),('events',3402),('registrations',3403),('notifications',3404)]:
  conf=conf.replace(f'http://{name}:3000',f'http://127.0.0.1:{port}')
 conf=conf.replace('/dev/stdout', f'"{W}/nginx-access.log"').replace('/dev/stderr',f'"{W}/nginx-error.log"')
 (W/'logs').mkdir(exist_ok=True)
 (W/'nginx.conf').write_text('daemon off;\nmaster_process off;\npid "'+str(W/'nginx.pid')+'";\nevents {}\nhttp {\n'+conf+'\n}\n')
 binary=os.getenv('NGINX') or shutil.which('nginx') or str(R/'nginx')
 subprocess.run([binary,'-p',str(W)+'/', '-c',str(W/'nginx.conf'),'-t'],check=True)
 launch('gateway',[binary,'-p',str(W)+'/', '-c',str(W/'nginx.conf')])
 ready('http://127.0.0.1:8480/health')
 if '--test' not in sys.argv:
  print('CampusEventos em http://127.0.0.1:8480/api/events/docs/ • Ctrl+C para terminar',flush=True)
  while all(p.poll() is None for p in procs):time.sleep(1)
  raise RuntimeError('Processo encerrado. Consulte runtime/*.log')
 # O teste sinaliza a janela de falha através de dois ficheiros temporários.
 import tempfile
 with tempfile.TemporaryDirectory() as signal:
  test=launch('smoke',[str(V),'tests/smoke.py','--base-url','http://127.0.0.1:8480'],env={'FAULT_DIR':signal})
  deadline=time.monotonic()+80
  while test.poll() is None:
   if time.monotonic()>deadline:raise RuntimeError('Tempo de teste excedido')
   if (Path(signal)/'stop').exists() and inbox.poll() is None:
    inbox.terminate()
    inbox.wait(timeout=5)
    (Path(signal)/'down').touch()
   if (Path(signal)/'restart').exists() and inbox.poll() is not None:
    inbox=notify()
    ready('http://127.0.0.1:3404/api/notifications/health')
    (Path(signal)/'up').touch()
    break
   time.sleep(.1)
  test.wait(timeout=60)
  print((W/'smoke.log').read_text())
  sys.exit(test.returncode)
except KeyboardInterrupt: pass
finally:
 for p in reversed(procs):
  if p.poll() is None:p.terminate()
 for p in reversed(procs):
  try:p.wait(timeout=8)
  except subprocess.TimeoutExpired:p.kill();p.wait()
 for f in logs:f.close()
