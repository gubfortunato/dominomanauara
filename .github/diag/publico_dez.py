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
# 31/12: uma semana de "Quem deixa o robo jogar" (so SELECT, so totais)
z('par', "SELECT dia, COUNT(*) AS ap, SUM(partidas) AS p, SUM(jogadas) AS j, SUM(trocas) AS t, SUM(escapou) AS e FROM parados GROUP BY dia ORDER BY dia")
z('parap', "SELECT COUNT(*) AS ap, SUM(p) AS p, SUM(j) AS j, SUM(t) AS t, SUM(e) AS e, SUM(e >= 2) AS e2, SUM(t >= 3) AS t3, SUM(e >= 2 OR t >= 3) AS rep, SUM(CASE WHEN e >= 2 OR t >= 3 THEN p ELSE 0 END) AS prep, SUM(CASE WHEN e >= 2 OR t >= 3 THEN j ELSE 0 END) AS jrep, SUM(CASE WHEN e >= 2 OR t >= 3 THEN t ELSE 0 END) AS trep FROM (SELECT aparelho, SUM(partidas) AS p, SUM(jogadas) AS j, SUM(trocas) AS t, SUM(escapou) AS e FROM parados WHERE dia >= '2026-12-24' GROUP BY aparelho)")
z('tempo', "SELECT * FROM tempo_uso WHERE dia >= '2026-12-14' ORDER BY dia")
z('vivo', "SELECT dia, partidas FROM vivo_dia WHERE dia >= '2026-12-14' ORDER BY dia")
z('rkj', "SELECT periodo, SUM(jogadas) AS j FROM calcada WHERE periodo IN ('S2026-12-14','S2026-12-21','S2026-12-28') GROUP BY periodo")
z('natav', "SELECT passo, SUM(n) AS n FROM funil_uso WHERE passo LIKE 'natal-%' GROUP BY passo ORDER BY passo")
z('msg', "SELECT tipo, COUNT(*) AS n, SUM(lower(texto) LIKE '%robô%' OR lower(texto) LIKE '%robo %' OR lower(texto) LIKE '%cadeira%' OR lower(texto) LIKE '%tirou da mesa%' OR lower(texto) LIKE '%saiu da mesa%' OR lower(texto) LIKE '%expuls%' OR lower(texto) LIKE '%tempo%') AS tema FROM mensagens WHERE criado_em >= 1798129200000 GROUP BY tipo")
z('msgt', "SELECT date((criado_em - 14400000)/1000,'unixepoch') AS dia, substr(texto,1,220) AS t FROM mensagens WHERE criado_em >= 1798129200000 AND (lower(texto) LIKE '%robô%' OR lower(texto) LIKE '%robo %' OR lower(texto) LIKE '%cadeira%' OR lower(texto) LIKE '%tirou da mesa%' OR lower(texto) LIKE '%saiu da mesa%' OR lower(texto) LIKE '%expuls%' OR lower(texto) LIKE '%tempo%') LIMIT 20")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
