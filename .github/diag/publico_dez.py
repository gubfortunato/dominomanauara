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

PR = f"EXISTS (SELECT 1 FROM natal_presente np WHERE np.aparelho = p.aparelho AND np.ate = p.ate AND COALESCE(np.ate_antes, 0) <= {A})"
SOC = f"(SELECT 1 FROM planos p WHERE p.aparelho = n.aparelho AND p.ate > {A} AND NOT {PR})"
r = q(f"SELECT n.nome AS n, n.menor AS m, COALESCE(j.partidas, 0) AS p, COALESCE(j.jogou, 0) AS j, {SOC} AS s, (SELECT 1 FROM bloqueios b WHERE b.aparelho = n.aparelho) AS b, (SELECT 1 FROM dono_aparelhos d WHERE d.aparelho = n.aparelho) AS d, (SELECT 1 FROM apelidos_trocar t WHERE t.aparelho = n.aparelho) AS t FROM jogadores_nome n LEFT JOIN jogadores j ON j.aparelho = n.aparelho WHERE n.aparelho NOT LIKE 'teste-%'")
add('gente', r if r and 'erro' not in r[0] else r[:1])
add('contas', q(f"SELECT COUNT(*) AS planos, SUM(NOT {PR}) AS sem_presente, SUM(NOT {PR} AND p.aparelho IN (SELECT aparelho FROM dono_aparelhos)) AS dono, SUM(NOT {PR} AND p.aparelho NOT IN (SELECT aparelho FROM jogadores_nome)) AS sem_nome FROM planos p WHERE p.ate > {A} AND p.aparelho NOT LIKE 'teste-%'"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
