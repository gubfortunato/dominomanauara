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
H0 = "date((pago_em - 14400000) / 1000, 'unixepoch') = '2026-12-21'"
add('vendas hoje: pessoas', q(f"SELECT COUNT(*) AS n, COUNT(DISTINCT aparelho) AS pessoas, SUM(aparelho IS NULL OR aparelho = '') AS sem_aparelho FROM pedidos WHERE status = 'pago' AND {H0}"))
add('duas compras da mesma pessoa hoje', q(f"SELECT COUNT(*) AS n, SUM(valor) AS soma FROM pedidos WHERE status = 'pago' AND {H0} GROUP BY aparelho HAVING COUNT(*) > 1"))
add('avisos do sino, ultimos', q("SELECT id, substr(chave,1,30) AS chave, titulo, datetime((em - 14400000)/1000,'unixepoch') AS em FROM caixa ORDER BY em DESC LIMIT 12"))
add('npsp', q("SELECT COUNT(*) AS n FROM nps_respostas"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
