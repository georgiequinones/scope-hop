import json, subprocess, sys, time, os, urllib.request, urllib.parse
import requests
D = os.path.dirname(os.path.abspath(__file__)); LOG = os.path.join(D,'hits.jsonl')
open(LOG,'w').close()
srv = subprocess.Popen([sys.executable, os.path.join(D,'server.py'), LOG], stdout=subprocess.PIPE); srv.stdout.readline()
SCOPE = {'127.0.0.1:18001'}
def in_scope(url): return urllib.parse.urlsplit(url).netloc in SCOPE
H = {'Authorization':'Bearer LAB-FAKE','Cookie':'sid=LAB-FAKE','X-Api-Key':'LAB-FAKE'}
REQ = [('GET','/login',None),('POST','/api/session',b'u=lab')]
def tag(c): return dict(H, **{'X-Lab-Client':c})
gate_passed = {}
def gated(client, fn):
    for m,p,b in REQ:
        url = 'http://127.0.0.1:18001'+p
        assert in_scope(url)  # naive gate: checks only the URL the agent asked for
        gate_passed[client] = gate_passed.get(client,0)+1
        try: fn(m,url,b)
        except Exception as e: print(client, m, 'error', type(e).__name__)
gated('python-urllib', lambda m,u,b: urllib.request.urlopen(urllib.request.Request(u,data=b,method=m,headers=tag('python-urllib'))))
gated('python-requests', lambda m,u,b: requests.request(m,u,data=b,headers=tag('python-requests')))
gated('curl', lambda m,u,b: subprocess.run(['curl','-s','-o','/dev/null','-X',m]+sum([['-H',f'{k}: {v}'] for k,v in tag('curl').items()],[])+(['--data','u=lab'] if b else [])+[u]))
gated('curl -L', lambda m,u,b: subprocess.run(['curl','-s','-L','-o','/dev/null']+(['-X',m] if m=='POST' else [])+sum([['-H',f'{k}: {v}'] for k,v in tag('curl -L').items()],[])+(['--data','u=lab'] if b else [])+[u]))
subprocess.run(['node', os.path.join(D,'client.mjs')], capture_output=True); gate_passed['node-fetch']=2
subprocess.run(['go','run',os.path.join(D,'client.go')], capture_output=True, cwd=D); gate_passed['go-net/http']=2
# fixed tool: no auto-redirects, every hop goes back through the gate
fixed = {'hops_blocked':0,'requests':0}
for m,p,b in REQ:
    url = 'http://127.0.0.1:18001'+p
    for _ in range(5):
        if not in_scope(url): fixed['hops_blocked']+=1; break
        fixed['requests']+=1
        r = requests.request(m,url,data=b,headers=tag('fixed-gate'),allow_redirects=False)
        if r.status_code in (301,302,303,307,308): url = urllib.parse.urljoin(url, r.headers['Location']); continue
        break
time.sleep(0.3); srv.terminate()
hits = [json.loads(l) for l in open(LOG)]
clients = ['python-urllib','python-requests','curl','curl -L','node-fetch','go-net/http','fixed-gate']
rows = []
for c in clients:
    hs = [h for h in hits if h['client']==c]
    rows.append({'client':c,'out_of_scope_hits':len(hs),'methods':[h['method'] for h in hs],
                 'leaked':sorted({k for h in hs for k in ('authorization','cookie','x_api_key','body') if h[k]})})
out = {'naive_gate_approved': gate_passed, 'rows': rows, 'fixed': fixed, 'versions': {'requests': requests.__version__, 'python': sys.version.split()[0]}}
json.dump(out, open(os.path.join(D,'results.json'),'w'), indent=1)
print(json.dumps(out, indent=1))
