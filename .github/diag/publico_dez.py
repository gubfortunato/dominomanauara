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
# 31/12 (dono: "analise todos os dados do adm"): so SELECT
z('dup', "SELECT COUNT(*) AS n, SUM(j.partidas) AS total, SUM(COALESCE(p.n,0)) AS contadas, SUM(j.semente) AS sem, SUM(CASE WHEN j.semente = 0 THEN j.partidas - COALESCE(p.n,0) ELSE 0 END) AS extra_novos, SUM(CASE WHEN j.semente = 1 THEN j.partidas - COALESCE(p.n,0) ELSE 0 END) AS extra_sem FROM jogadores j LEFT JOIN (SELECT aparelho, SUM(n) AS n FROM partidas_dia GROUP BY aparelho) p ON p.aparelho = j.aparelho WHERE j.informou = 1 AND j.partidas > 0")
z('dup2', "SELECT COUNT(*) AS n, SUM(j.partidas - COALESCE(p.n,0)) AS extra FROM jogadores j LEFT JOIN (SELECT aparelho, SUM(n) AS n FROM partidas_dia GROUP BY aparelho) p ON p.aparelho = j.aparelho WHERE j.informou = 1 AND j.semente = 0 AND j.partidas - COALESCE(p.n,0) > 5")
z('d30', "SELECT COUNT(DISTINCT aparelho) AS ap, SUM(n) AS n FROM partidas_dia WHERE dia >= date('now','-4 hours','-29 days')")
z('pdmin', "SELECT MIN(dia) AS m, SUM(n) AS n FROM partidas_dia")
z('trocas', "WITH n AS (SELECT j.aparelho, lower(trim(x.nome)) AS nome, j.primeiro, j.ultimo, j.partidas FROM jogadores j JOIN jogadores_nome x ON x.aparelho = j.aparelho WHERE x.nome IS NOT NULL AND length(trim(x.nome)) >= 3 AND x.menor = 0) SELECT COUNT(DISTINCT a.aparelho) AS velhos FROM n a JOIN n b ON b.nome = a.nome AND b.aparelho <> a.aparelho AND b.primeiro BETWEEN a.ultimo - 86400000 AND a.ultimo + 7 * 86400000 AND b.ultimo > a.ultimo")
z('trocas5', "WITH n AS (SELECT j.aparelho, lower(trim(x.nome)) AS nome, j.primeiro, j.ultimo, j.partidas FROM jogadores j JOIN jogadores_nome x ON x.aparelho = j.aparelho WHERE x.nome IS NOT NULL AND length(trim(x.nome)) >= 3 AND x.menor = 0) SELECT COUNT(DISTINCT a.aparelho) AS velhos FROM n a JOIN n b ON b.nome = a.nome AND b.aparelho <> a.aparelho AND b.primeiro BETWEEN a.ultimo - 86400000 AND a.ultimo + 7 * 86400000 AND b.ultimo > a.ultimo WHERE a.partidas >= 5 AND a.ultimo < (strftime('%s','now') - 7*86400) * 1000")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
