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
add('aparelhos do dono', q(f"SELECT (p.ate>{A}) AS valendo, EXISTS(SELECT 1 FROM pedidos d WHERE d.aparelho=x.aparelho AND d.status='pago') AS pagou, (x.aparelho IN (SELECT aparelho FROM cortesias)) AS cortesia, (SELECT produto FROM pedidos d WHERE d.aparelho=x.aparelho AND d.status='pago' ORDER BY pago_em DESC LIMIT 1) AS prod, (SELECT nome FROM jogadores_nome n WHERE n.aparelho=x.aparelho) AS nome, (SELECT date((ultimo-14400000)/1000,'unixepoch') FROM jogadores j WHERE j.aparelho=x.aparelho) AS ult, x.aparelho IN (SELECT aparelho FROM avisos_id) AS aviso FROM dono_aparelhos x LEFT JOIN planos p ON p.aparelho=x.aparelho"))
add('cortesias', q(f"SELECT (SELECT nome FROM jogadores_nome n WHERE n.aparelho=x.aparelho) AS nome, EXISTS(SELECT 1 FROM pedidos d WHERE d.aparelho=x.aparelho AND d.status='pago') AS pagou FROM cortesias x"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
