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
# 23/12 (pedido do dono): impulsionamento do Reels, 23 a 27/12. Só SELECT, só totais por dia
INI = 1797393600000   # 16/12/2026 0h em Manaus
D = "date((j.primeiro - 14400000) / 1000, 'unixepoch')"
JN = f"j.primeiro >= {INI} AND j.semente = 0 AND " + "j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT da.aparelho FROM dono_aparelhos da)"
JS = "EXISTS (SELECT 1 FROM planos pl WHERE pl.aparelho = j.aparelho AND pl.desde < j.primeiro - 600000)"   # sócio antigo que só trocou de aparelho
z('mesas rapidas criadas por hora', "SELECT strftime('%d %H', (criado_em-14400000)/1000,'unixepoch') AS h, COUNT(*) AS n FROM mesas_criadas WHERE criado_em > unixepoch()*1000-36*3600000 GROUP BY h ORDER BY h")
z('faixa de mesas_criadas', "SELECT COUNT(*) AS n, datetime((MIN(criado_em)-14400000)/1000,'unixepoch') AS de, datetime((MAX(criado_em)-14400000)/1000,'unixepoch') AS ate FROM mesas_criadas")
z('uso mesa rapida e amigos por dia', "SELECT dia, SUM(publicas) AS rapidas, SUM(partidas) AS amigos, SUM(mesas) AS mesas, COUNT(*) AS ap FROM limites WHERE dia >= '2026-12-18' GROUP BY dia ORDER BY dia")
z('usos no app', "SELECT dia, passo, SUM(n) AS n FROM funil_uso WHERE dia >= '2026-12-22' AND passo LIKE '%rapida%' GROUP BY dia, passo")
z('tentou jogar com o app: bloqueios da rede (nao juntos)', "SELECT COUNT(*) AS n FROM rede_bloqueio")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
