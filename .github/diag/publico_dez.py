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

FM = "strftime('%Y-%m-%d %H:%M', (p.ate - 14400000) / 1000, 'unixepoch')"
z('presentes_valendo', f"SELECT CASE n.via WHEN 'passe' THEN 'passe' ELSE 'outros' END AS via, {FM} AS fim_manaus, COUNT(*) AS aparelhos FROM natal_presente n JOIN planos p ON p.aparelho = n.aparelho WHERE p.ate = n.ate AND p.ate > CAST(strftime('%s','now') AS INTEGER) * 1000 GROUP BY 1, 2 ORDER BY 2, 1")
z('fora_de_23h59', f"SELECT COUNT(*) AS n FROM natal_presente n JOIN planos p ON p.aparelho = n.aparelho WHERE p.ate = n.ate AND p.ate > CAST(strftime('%s','now') AS INTEGER) * 1000 AND substr({FM}, 12) <> '23:59'")
z('mudou_o_fim', "SELECT n.via, COUNT(*) AS n, SUM(p.ate > n.ate) AS depois, SUM(p.ate < n.ate) AS antes FROM natal_presente n JOIN planos p ON p.aparelho = n.aparelho WHERE p.ate <> n.ate GROUP BY 1")
z('lista_parceiro', "SELECT COUNT(*) AS linhas FROM rede_parceiro")
z('conta_parceiro', "SELECT dia, tipo, n FROM rede_dia WHERE tipo IN ('querparceiro', 'formoupar')")
z('falhas_recentes', "SELECT * FROM falhas ORDER BY hora DESC LIMIT 6")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
