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
add('sem plano com mais de 15 no dia', q("""SELECT x.dia, strftime('%w', x.dia) AS sem, x.n, (x.aparelho LIKE 'teste-%') AS teste, x.aparelho IN (SELECT aparelho FROM dono_aparelhos) AS dono, x.aparelho IN (SELECT de FROM codigos_unidos) AS trocou, (SELECT partidas FROM limites l WHERE l.aparelho=x.aparelho AND l.dia=x.dia) AS lim_part, (SELECT mesas FROM limites l WHERE l.aparelho=x.aparelho AND l.dia=x.dia) AS lim_mesas, (SELECT publicas FROM limites l WHERE l.aparelho=x.aparelho AND l.dia=x.dia) AS lim_pub, (SELECT COUNT(*) FROM pedidos p WHERE p.aparelho=x.aparelho AND p.status='pago') AS pagou, (SELECT COUNT(*) FROM jogadores j WHERE j.aparelho=x.aparelho) AS jog, x.aparelho AS ap FROM partidas_dia x WHERE x.dia>='2026-12-08' AND x.n>15 AND x.aparelho NOT IN (SELECT aparelho FROM planos) ORDER BY x.n DESC"""))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
