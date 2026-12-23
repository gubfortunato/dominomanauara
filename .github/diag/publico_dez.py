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
z('novos', f"SELECT {D} AS dia, COUNT(*) AS novos, SUM(((j.primeiro - 14400000) % 86400000) < 75600000) AS ate21h, SUM(j.jogou > 0) AS jogaram_mao, SUM(j.partidas > 0) AS terminaram_partida FROM jogadores j WHERE {JN} GROUP BY dia ORDER BY dia")
z('vendas_de_novos', f"SELECT {D} AS dia_da_chegada, COUNT(DISTINCT p.aparelho) AS viraram_socio, COUNT(*) AS pagamentos, ROUND(SUM(p.valor), 2) AS valor FROM jogadores j JOIN pedidos p ON p.aparelho = j.aparelho WHERE {JN} AND p.status = 'pago' AND p.pago_em >= j.primeiro GROUP BY dia_da_chegada ORDER BY dia_da_chegada")
z('presente_natal_em_novos', f"SELECT {D} AS dia, n.via AS via, COUNT(*) AS n FROM jogadores j JOIN natal_presente n ON n.aparelho = j.aparelho WHERE {JN} GROUP BY dia, via ORDER BY dia")
z('entradas', "SELECT dia, modo, n FROM funil_uso WHERE passo = 'entrada' AND dia >= '2026-12-16' ORDER BY dia, modo")
add('hora', [int((time.time() * 1000 - 14400000) / 1000 % 86400 / 60)])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
