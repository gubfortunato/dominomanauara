# 22/12: numeros do Desafio das Confrarias para planejar 2027 (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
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
H0 = "date((pago_em - 14400000) / 1000, 'unixepoch') = '2026-12-21'"


add('caixa', q("SELECT id, substr(chave,1,40) AS k, titulo, texto, url, strftime('%d/%m %H:%M', em/1000-14400, 'unixepoch') AS d FROM caixa ORDER BY id DESC LIMIT 70"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
