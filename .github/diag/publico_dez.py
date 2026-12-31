# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request, urllib.error
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
M = "date((%s - 14400000) / 1000, 'unixepoch')"
P = M % 'pago_em'
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
def z(t,sql): add(t, q(sql)); time.sleep(4)
# 31/12: confere a rota dos campeoes no ar (so GET)
import urllib.request
def g(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'user-agent':'Mozilla/5.0','origin':'https://dominomanauara.com.br'}),timeout=20); return [r.status, r.read().decode()]
    except Exception as e: return [0,str(e)[:200]]
a=g('https://api.gubfort.workers.dev/campeoes?aparelho=teste-conferencia-0001'); L.append('== campeoes'); L.append(str(a[0]))
try:
    j=json.loads(a[1]); f=j.get('ano2026'); L.append(json.dumps(f and {'aberto':f['aberto'],'top':[[x['nome'],x['pontos'],x.get('f'),bool(x.get('av') or x.get('foto'))] for x in f['top']],'dez':f['dez'] and [f['dez']['nome'],f['dez']['pontos']],'turma':f['turma']},ensure_ascii=False)); L.append(json.dumps([[x['nome'],x['quando']] for x in j['hall']['sabado']][:6]+[[x['nome'],x['quando']] for x in j['hall']['copa']],ensure_ascii=False))
except Exception as e: L.append(str(e)+a[1][:200])
r=g('https://api.gubfort.workers.dev/ranking?aparelho=teste-conferencia-0001'); L.append('== ranking'); L.append(str(r[0])+' '+str(list(json.loads(r[1]).keys()) if r[0]==200 else r[1][:200]))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
