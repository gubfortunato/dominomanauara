# 22/12: Passo 0 do funil dos novos (pedido do dono). Só SELECT, só contas. Sai criptografado.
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
H0 = "date((pago_em - 14400000) / 1000, 'unixepoch') = '2026-12-21'"

D14 = "date((strftime('%s','now') - 14400) - 14 * 86400, 'unixepoch')"
HOJE = "date((strftime('%s','now') - 14400), 'unixepoch')"
add('primeiro dia do funil', q("SELECT MIN(dia) AS de, MAX(dia) AS ate FROM funil_uso"))
add('14 dias completos por passo', q(f"SELECT passo, SUM(n) AS n FROM funil_uso WHERE dia >= {D14} AND dia < {HOJE} GROUP BY passo ORDER BY n DESC"))
add('14 dias por passo e modo', q(f"SELECT modo, passo, SUM(n) AS n FROM funil_uso WHERE dia >= {D14} AND dia < {HOJE} GROUP BY modo, passo ORDER BY modo, n DESC"))
add('por dia', q(f"SELECT dia, SUM(CASE WHEN passo='entrada' THEN n END) AS entrada, SUM(CASE WHEN passo='comecar' THEN n END) AS comecar, SUM(CASE WHEN passo='perfil' THEN n END) AS perfil, SUM(CASE WHEN passo='bv-aprender' THEN n END) AS aprender, SUM(CASE WHEN passo='bv-ja' THEN n END) AS ja, SUM(CASE WHEN passo='bv-pulou' THEN n END) AS pulou, SUM(CASE WHEN passo='licao' THEN n END) AS licao, SUM(CASE WHEN passo='treino' THEN n END) AS treino, SUM(CASE WHEN passo='mao' THEN n END) AS mao, SUM(CASE WHEN passo='mao-fim' THEN n END) AS maofim, SUM(CASE WHEN passo='partida-fim' THEN n END) AS partida FROM funil_uso WHERE dia >= {D14} GROUP BY dia ORDER BY dia"))
SEM = "semente = 0 AND aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM cortesias) AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
DM = "date((primeiro - 14400000) / 1000, 'unixepoch')"
add('novos com perfil, 14 dias completos', q(f"SELECT COUNT(*) AS novos, SUM(CASE WHEN jogou THEN 1 ELSE 0 END) AS jogaram, SUM(CASE WHEN date((ultimo - 14400000) / 1000, 'unixepoch') > {DM} THEN 1 ELSE 0 END) AS voltaram_outro_dia, SUM(CASE WHEN NOT jogou AND date((ultimo - 14400000) / 1000, 'unixepoch') > {DM} THEN 1 ELSE 0 END) AS sem_jogar_mas_voltou FROM jogadores WHERE {SEM} AND {DM} >= {D14} AND {DM} < {HOJE}"))
add('novos por dia', q(f"SELECT {DM} AS dia, COUNT(*) AS novos, SUM(CASE WHEN jogou THEN 1 ELSE 0 END) AS jogaram FROM jogadores WHERE {SEM} AND {DM} >= {D14} GROUP BY dia ORDER BY dia"))
add('os 14 dias de antes', q(f"SELECT COUNT(*) AS novos, SUM(CASE WHEN jogou THEN 1 ELSE 0 END) AS jogaram FROM jogadores WHERE {SEM} AND {DM} < {D14} AND {DM} >= date((strftime('%s','now') - 14400) - 28 * 86400, 'unixepoch')"))
add('quanto tempo ficou quem nao jogou (min)', q(f"SELECT CASE WHEN ultimo - primeiro < 60000 THEN '0 a 1' WHEN ultimo - primeiro < 180000 THEN '1 a 3' WHEN ultimo - primeiro < 600000 THEN '3 a 10' WHEN ultimo - primeiro < 86400000 THEN '10 min a 1 dia' ELSE 'mais de 1 dia' END AS faixa, COUNT(*) AS n FROM jogadores WHERE {SEM} AND NOT jogou AND {DM} >= {D14} AND {DM} < {HOJE} GROUP BY faixa ORDER BY n DESC"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
