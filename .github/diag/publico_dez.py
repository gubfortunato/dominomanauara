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
    add(f'ap{k+1}', [{'dias': t['dias'], 'n': t['n'], 'ult': t['ult'],
      'calc': [(r['periodo'], r['jogadas'], r['jogadas_gente']) for r in q(f"SELECT periodo, jogadas, jogadas_gente FROM calcada WHERE aparelho={a} ORDER BY atualizado DESC LIMIT 4")],
      'irmaos': [(r['plano'], r['desde'], r['ult'], r['part'], r['num']) for r in q(f"SELECT datetime((p.ate-14400000)/1000,'unixepoch') AS plano, datetime((p.desde-14400000)/1000,'unixepoch') AS desde, (SELECT datetime((g.ultimo-14400000)/1000,'unixepoch') FROM jogadores g WHERE g.aparelho=n.aparelho) AS ult, (SELECT g.partidas FROM jogadores g WHERE g.aparelho=n.aparelho) AS part, (SELECT x.numero FROM socio_numeros x WHERE x.codigo=p.codigo) AS num FROM jogadores_nome n LEFT JOIN planos p ON p.aparelho=n.aparelho WHERE n.aparelho<>{a} AND lower(n.nome)=(SELECT lower(nome) FROM jogadores_nome WHERE aparelho={a}) LIMIT 5")],
      'vinc': q(f"SELECT COUNT(*) AS n, SUM(EXISTS(SELECT 1 FROM planos p WHERE p.aparelho=CASE WHEN v.a={a} THEN v.b ELSE v.a END AND p.ate>{A})) AS com_plano FROM vinculos v WHERE v.a={a} OR v.b={a}")}])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
