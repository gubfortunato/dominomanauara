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
z('origem', "SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM aparelhos t WHERE t.aparelho = j.aparelho)) AS aparelhos, SUM(EXISTS (SELECT 1 FROM jogadores_vistos t WHERE t.aparelho = j.aparelho)) AS vistos, SUM(EXISTS (SELECT 1 FROM calcada t WHERE t.aparelho = j.aparelho)) AS calcada, SUM(EXISTS (SELECT 1 FROM ranking t WHERE t.aparelho = j.aparelho)) AS ranking, SUM(EXISTS (SELECT 1 FROM progresso t WHERE t.aparelho = j.aparelho)) AS progresso, SUM(EXISTS (SELECT 1 FROM planos t WHERE t.aparelho = j.aparelho)) AS planos, SUM(EXISTS (SELECT 1 FROM presenca t WHERE t.aparelho = j.aparelho)) AS presenca, SUM(EXISTS (SELECT 1 FROM jogadores_nome t WHERE t.aparelho = j.aparelho)) AS nome, SUM(EXISTS (SELECT 1 FROM pedidos t WHERE t.aparelho = j.aparelho)) AS pedidos, SUM(EXISTS (SELECT 1 FROM limites t WHERE t.aparelho = j.aparelho)) AS limites, SUM(EXISTS (SELECT 1 FROM dono_aparelhos t WHERE t.aparelho = j.aparelho)) AS dono, SUM(EXISTS (SELECT 1 FROM cortesias t WHERE t.aparelho = j.aparelho)) AS cortesia FROM jogadores j WHERE j.semente = 1 AND j.primeiro >= 1793764800000 AND NOT EXISTS (SELECT 1 FROM acessos_hora a WHERE a.aparelho = j.aparelho)")
z('origem2', "SELECT substr(j.aparelho,1,7) AS pre, length(j.aparelho) AS t, COUNT(*) AS n FROM jogadores j WHERE j.semente = 1 AND j.primeiro >= 1793764800000 AND NOT EXISTS (SELECT 1 FROM acessos_hora a WHERE a.aparelho = j.aparelho) GROUP BY pre, t ORDER BY n DESC LIMIT 12")
z('origem3', "SELECT date((j.primeiro - 14400000)/1000,'unixepoch') AS dia, j.jogou, COUNT(*) AS n, SUM((SELECT COUNT(*) FROM limites l WHERE l.aparelho = j.aparelho AND l.partidas > 0)) AS partidas FROM jogadores j WHERE j.semente = 1 AND j.primeiro >= 1793764800000 AND NOT EXISTS (SELECT 1 FROM acessos_hora a WHERE a.aparelho = j.aparelho) GROUP BY dia, j.jogou ORDER BY dia")
z('conv', "SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM planos x WHERE x.aparelho = c.aparelho AND x.ate > 0 AND x.desde >= c.em)) AS plano, SUM(EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = c.aparelho AND d.status = 'pago' AND d.pago_em >= c.em)) AS pagou, SUM(EXISTS (SELECT 1 FROM natal_presente x WHERE x.aparelho = c.aparelho)) AS natal FROM convites c WHERE c.em > (strftime('%s','now') - 2592000) * 1000")
z('convtudo', "SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = c.aparelho AND d.status = 'pago' AND d.pago_em >= c.em)) AS pagou FROM convites c")
z('convq', "SELECT date((c.em - 14400000)/1000,'unixepoch') AS dia, date((g.ultimo - 14400000)/1000,'unixepoch') AS ult, g.partidas FROM convites c LEFT JOIN jogadores g ON g.aparelho = c.aparelho WHERE c.quarta = 1 ORDER BY c.em")
z('nomes', "SELECT COUNT(*) AS n, SUM(menor) AS menores FROM jogadores_nome")
z('avis2', "SELECT COUNT(DISTINCT i.aparelho) AS ap, SUM(EXISTS (SELECT 1 FROM acessos_hora a WHERE a.aparelho = i.aparelho AND a.dia >= date('now','-30 days'))) AS ativos30 FROM avisos_id i")
z('foraj', "SELECT COUNT(*) AS n FROM jogadores WHERE aparelho IN (SELECT aparelho FROM dono_aparelhos) OR aparelho IN (SELECT aparelho FROM cortesias)")
z('parad', "SELECT COUNT(DISTINCT aparelho) AS ap FROM parados")
z('esq', "SELECT sql FROM sqlite_master WHERE name = 'parados'")
z('npsn', "SELECT COUNT(*) AS n FROM nps")
z('limdia', "SELECT dia, COUNT(*) AS ap, SUM(partidas) AS p FROM limites GROUP BY dia ORDER BY dia DESC LIMIT 5")
z('mensal', "SELECT substr(dia,1,7) AS mes, COUNT(DISTINCT aparelho) AS ap FROM acessos_hora GROUP BY mes")
z('msgs', "SELECT COUNT(*) AS n FROM mensagens")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
