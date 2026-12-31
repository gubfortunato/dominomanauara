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

FM = "strftime('%Y-%m-%d %H:%M:%S', (p.ate - 14400000) / 1000, 'unixepoch')"
z('presentes_natal_por_fim', f"SELECT n.via, {FM} AS fim_manaus, COUNT(*) AS aparelhos, SUM(p.ate = n.ate) AS ainda_e_presente FROM natal_presente n JOIN planos p ON p.aparelho = n.aparelho WHERE p.ate = n.ate GROUP BY 1, 2 ORDER BY 2, 1")
z('ganharam_e_mudou_o_fim', "SELECT COUNT(*) AS n, SUM(p.ate > n.ate) AS depois, SUM(p.ate < n.ate) AS antes FROM natal_presente n JOIN planos p ON p.aparelho = n.aparelho WHERE p.ate <> n.ate")
z('valendo_por_dia_e_hora', f"SELECT substr({FM}, 1, 16) AS fim_manaus, COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM natal_presente n WHERE n.aparelho = p.aparelho AND n.ate = p.ate)) AS presente_natal, SUM(EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago')) AS ja_pagou FROM planos p WHERE p.ate > strftime('%s','now') * 1000 AND p.ate < 1799294400000 GROUP BY 1 ORDER BY 1")
z('tabelas', "SELECT name FROM sqlite_master WHERE type = 'table' AND (name LIKE '%present%' OR name LIKE '%cortes%' OR name LIKE '%plano%')")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
