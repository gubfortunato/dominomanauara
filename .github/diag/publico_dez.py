# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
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
add('por produto, de agora ate 31/12', q(BASE + f" SELECT produto, COALESCE(ativa,0) AS ativa, COUNT(*) AS n, ROUND(SUM(valor),2) AS valor, SUM(mensais>1) AS ja_renovou FROM v WHERE ate>={A} AND ate<{FIM} GROUP BY 1,2 ORDER BY 1,2"))
add('por dia, so mensais', q(BASE + f" SELECT date((ate-14400000)/1000,'unixepoch') AS dia, produto, COALESCE(ativa,0) AS ativa, COUNT(*) AS n FROM v WHERE ate>={A} AND ate<{FIM} AND produto IN ('ap1','apm') GROUP BY 1,2,3 ORDER BY 1,2"))
add('valores dos mensais', q(BASE + f" SELECT produto, valor, COUNT(*) AS n FROM v WHERE ate>={A} AND ate<{FIM} AND produto IN ('ap1','apm') GROUP BY 1,2"))
add('socios ativos agora por produto', q(BASE + f" SELECT produto, COALESCE(ativa,0) AS ativa, COUNT(*) AS n FROM v WHERE ate>={A} GROUP BY 1,2"))
add('cobranca no cartao ate 31/12 (auditoria do Asaas)', q("SELECT s.produto, COUNT(*) AS n, ROUND(SUM(au.proxima_valor),2) AS valor, MIN(au.proxima) AS de, MAX(au.proxima) AS ate FROM assinaturas s JOIN assinaturas_auditoria au ON au.pedido=s.pedido WHERE s.status='ativa' AND au.proxima BETWEEN '2026-12-23' AND '2026-12-31' GROUP BY 1"))
add('avulsos que venceram de 01/12 ate agora e se voltaram', q(f"SELECT COUNT(*) AS vencidos FROM planos WHERE ate < {A} AND ate >= strftime('%s','2026-12-01 04:00:00')*1000"))
add('mensal avulso: segunda compra (pagos 01/11 a 20/11)', q(f"SELECT COUNT(*) AS n, SUM(EXISTS(SELECT 1 FROM pedidos y WHERE y.aparelho=x.aparelho AND y.status='pago' AND y.pago_em>x.pago_em)) AS pagou_de_novo FROM pedidos x WHERE x.status='pago' AND x.produto='ap1' AND {FORA.replace('aparelho','x.aparelho',1).replace('AND aparelho','AND x.aparelho')} AND x.pago_em>=strftime('%s','2026-11-01 04:00:00')*1000 AND x.pago_em<strftime('%s','2026-11-21 04:00:00')*1000"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
