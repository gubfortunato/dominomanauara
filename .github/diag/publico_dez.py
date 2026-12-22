# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
c, t = pega('https://api.gubfort.workers.dev/desafio')
try:
    j = json.loads(t); d = j['desafio']; add('api /desafio', [{'http': c, 'ano': d['ano'], 'depois': d['depois'], 'aberto': d['aberto'], 'campea': d.get('campea'), 'campeas': d.get('campeas'), 'final': d.get('final'), 'top': [(r['nome'], r['pontos']) for r in d['ranking'][:3]], 'total': d['total']}])
except Exception as e: add('api /desafio', [{'http': c, 'texto': t[:300], 'e': repr(e)}])
c, t = pega('https://dominomanauara.com.br/versao.txt'); add('site versao', [{'http': c, 't': t[:60]}])
c, t = pega('https://dominomanauara.com.br/'); add('site index', [{'http': c, 'tam': len(t), 'cpaRnk': 'id="cpaRnk"' in t, 'build': t[t.find("APP_BUILD = '"):][:45]}])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
