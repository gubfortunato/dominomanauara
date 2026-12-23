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
DD = 86400000
add('pausa e testes', [{'pausado': len(q("SELECT 1 FROM marcos WHERE chave='natal26-pausa'")), 'presentes': q("SELECT COUNT(*) AS n FROM natal_presente"), 'convites': q("SELECT COUNT(*) AS n FROM natal_convite")}])
B = "j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND j.aparelho NOT IN (SELECT aparelho FROM bloqueios) AND j.aparelho NOT IN (SELECT aparelho FROM jogadores_nome WHERE menor=1)"
SP = f"j.aparelho NOT IN (SELECT aparelho FROM planos WHERE ate>{A})"
for d in (2, 7, 30): add(f'aparelhos vistos em {d} dias', q(f"SELECT COUNT(*) AS total, SUM({SP}) AS sem_plano, SUM({SP} AND j.aparelho IN (SELECT aparelho FROM avisos_id)) AS sem_plano_com_aviso FROM jogadores j WHERE {B} AND j.ultimo>{A-d*DD}"))
add('sem plano com aviso, todos', q(f"SELECT COUNT(DISTINCT j.aparelho) AS n FROM jogadores j JOIN avisos_id i ON i.aparelho=j.aparelho WHERE {B} AND {SP}"))
add('socios pagantes ativos (embaixadores)', q(f"SELECT COUNT(*) AS n, SUM(p.aparelho IN (SELECT aparelho FROM avisos_id)) AS com_aviso FROM planos p WHERE p.ate>{A} AND EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho=p.aparelho AND d.status='pago') AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"))
U = "(SELECT produto FROM pedidos x WHERE x.aparelho=p.aparelho AND x.status='pago' ORDER BY pago_em DESC LIMIT 1)"
add('passes valendo em 24/12', q(f"SELECT {U} AS prod, COUNT(*) AS n FROM planos p WHERE p.ate>{A} AND {U} IN ('aps','apq') AND p.ate>strftime('%s','2026-12-24 04:00:00')*1000 GROUP BY 1"))
add('vencem nos dias do presente, por produto', q(f"SELECT date((p.ate-14400000)/1000,'unixepoch') AS dia, {U} AS prod, COUNT(*) AS n FROM planos p WHERE p.ate>={A} AND p.ate<strftime('%s','2026-12-26 04:00:00')*1000 GROUP BY 1,2"))
add('receita por dia', q(f"SELECT {M % 'pago_em'} AS dia, COUNT(*) AS n, ROUND(SUM(valor),2) AS v FROM pedidos WHERE status='pago' AND pago_em>{A-10*DD} AND {FORA} GROUP BY 1"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
