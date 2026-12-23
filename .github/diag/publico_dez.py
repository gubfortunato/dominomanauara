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
W = f"ate>={A} AND ate<{FIM} AND produto='ap1'"
add('dos avulsos, quantos com aviso ligado / lembrete ja enviado', q(BASE + f" SELECT COUNT(*) AS n, SUM(EXISTS(SELECT 1 FROM avisos_id i WHERE i.aparelho=v.aparelho)) AS com_aviso, SUM(EXISTS(SELECT 1 FROM lembretes_plano l WHERE l.aparelho=v.aparelho AND l.ate=v.ate)) AS lembrados, SUM(EXISTS(SELECT 1 FROM pedidos x WHERE x.aparelho=v.aparelho AND x.status='pago' AND x.pago_em<(SELECT MAX(pago_em) FROM pedidos y WHERE y.aparelho=v.aparelho AND y.status='pago'))) AS ja_tinha_pago_antes FROM v WHERE {W}"))
add('jogou nos ultimos 7 dias', q(BASE + f" SELECT COUNT(DISTINCT v.aparelho) AS n FROM v JOIN presenca pr ON pr.aparelho=v.aparelho WHERE {W} AND pr.dia>='2026-12-16'"))
add('cobrancas no cartao', q("SELECT s.produto, au.proxima, au.proxima_valor FROM assinaturas s LEFT JOIN assinaturas_auditoria au ON au.pedido=s.pedido JOIN planos p ON p.aparelho=s.aparelho WHERE s.status='ativa' AND p.ate<"+FIM))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
