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
for num in (204, 180, 207):
    ap = q(f"SELECT p.aparelho FROM planos p JOIN socio_numeros n ON n.codigo=p.codigo WHERE n.numero={num}")
    r = pega('https://api.gubfort.workers.dev/plano?aparelho=' + ap[0]['aparelho']) if ap and 'aparelho' in ap[0] else (0, '')
    try: add(f'plano {num}', [{'status': r[0], 'renova': json.loads(r[1]).get('renova')}])
    except Exception: add(f'plano {num}', [{'status': r[0]}])
J = f"SELECT aparelho FROM jogadores WHERE ultimo>{A}-7*86400000 AND aparelho NOT LIKE 'teste-%'"
add('jogadores 7 dias e avisos ligados', q(f"SELECT COUNT(*) AS n, SUM(j.aparelho IN (SELECT aparelho FROM avisos_id)) AS com_aviso, SUM(j.aparelho IN (SELECT aparelho FROM planos WHERE ate>{A})) AS socios, SUM(j.aparelho IN (SELECT aparelho FROM planos WHERE ate>{A}) AND j.aparelho IN (SELECT aparelho FROM avisos_id)) AS socios_com FROM ({J}) j"))
add('socios ativos com aviso', q(f"SELECT COUNT(*) AS n, SUM(aparelho IN (SELECT aparelho FROM avisos_id)) AS com FROM planos WHERE ate>{A} AND aparelho NOT LIKE 'teste-%'"))
add('servico do aviso', q("SELECT CASE WHEN endpoint LIKE '%push.apple%' THEN 'iPhone' WHEN endpoint LIKE '%googleapis%' THEN 'Android/Chrome' ELSE 'outro' END AS s, COUNT(*) AS n FROM avisos GROUP BY 1"))
add('funil modo ultimos 7 dias', q("SELECT passo, modo, SUM(n) AS n FROM funil_uso WHERE dia>='2026-12-16' GROUP BY 1,2 ORDER BY 1,3 DESC LIMIT 40"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
