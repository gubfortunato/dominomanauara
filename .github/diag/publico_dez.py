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
COM = "strftime('%s','2026-12-21 21:46:00')*1000"
FIM = "strftime('%s','2027-01-01 04:00:00')*1000"
FP = FORA.replace('aparelho', 'p.aparelho', 1)
BASE = f"""WITH ult AS (SELECT aparelho, produto, valor, pago_em, ROW_NUMBER() OVER (PARTITION BY aparelho ORDER BY pago_em DESC) AS k FROM pedidos WHERE status='pago'),
 v AS (SELECT p.aparelho, p.ate, COALESCE(u.produto,'sem pagamento') AS produto, u.valor AS valor, (SELECT MAX(a.status='ativa') FROM assinaturas a WHERE a.aparelho=p.aparelho) AS ativa,
  (SELECT COUNT(*) FROM pedidos x WHERE x.aparelho=p.aparelho AND x.status='pago' AND x.produto IN ('ap1','apm')) AS mensais
  FROM planos p LEFT JOIN ult u ON u.aparelho=p.aparelho AND u.k=1 WHERE p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos))"""
T = q("SELECT aparelho, COUNT(*) AS dias, SUM(n) AS n, MAX(n) AS mx, MAX(dia) AS ult FROM partidas_dia WHERE dia>='2026-12-08' AND n>15 AND aparelho NOT IN (SELECT aparelho FROM planos) GROUP BY 1 ORDER BY 3 DESC LIMIT 9")
for k, t in enumerate(T):
    a = "'" + t['aparelho'] + "'"
    add(f'ap{k+1}', [dict({x: t[x] for x in t if x != 'aparelho'}, j=q(f"SELECT date((primeiro-14400000)/1000,'unixepoch') AS pri, datetime((ultimo-14400000)/1000,'unixepoch') AS ult, partidas, maos FROM jogadores WHERE aparelho={a}"), menor=[r['menor'] for r in q(f"SELECT menor FROM jogadores_nome WHERE aparelho={a}")], bloq=len(q(f"SELECT 1 FROM bloqueios WHERE aparelho={a}")), burla=q(f"SELECT dia, tipo, via FROM burlas WHERE aparelho={a} ORDER BY dia DESC LIMIT 4"), pres=q(f"SELECT tela, modo FROM presenca WHERE aparelho={a}"))])
    add(f'ap{k+1} dias', [{'pd': [(r['dia'][5:], r['n']) for r in q(f"SELECT dia, n FROM partidas_dia WHERE aparelho={a} AND dia>='2026-12-16' ORDER BY dia")], 'off': [(r['dia'][5:], r['n']) for r in q(f"SELECT dia, n FROM offline_uso WHERE aparelho={a} ORDER BY dia")], 'lim': [(r['dia'][5:], r['partidas'], r['publicas']) for r in q(f"SELECT dia, partidas, publicas FROM limites WHERE aparelho={a} ORDER BY dia")], 'horas': [(r['dia'][5:], r['h']) for r in q(f"SELECT dia, COUNT(*) AS h FROM acessos_hora WHERE aparelho={a} AND dia>='2026-12-16' GROUP BY 1 ORDER BY 1")]}])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
