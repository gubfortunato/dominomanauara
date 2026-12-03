# 03/12 (só leitura; dono: "Quanto tempo cada jogador tem pra jogar? ... Acho que está rapido demais. Quero reavaliar"):
# quanto tempo as pessoas levam de verdade para jogar na mesa online (tabela ritmo, 30 dias). Só totais e percentis.
import json, subprocess, sys
OUT = sys.argv[1]; L = ['== tempo de jogada das pessoas na mesa online (só totais)']
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout)[-300:]}]
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
add('geral', q(f"SELECT MIN(dia) AS de, MAX(dia) AS ate, COUNT(DISTINCT aparelho) AS aparelhos, SUM(jogadas) AS jogadas, SUM(rapidas) AS rapidas, ROUND(1.0 * SUM(soma_ms) / SUM(jogadas) / 1000, 2) AS media_s FROM ritmo WHERE {FORA}"))
add('por dia (14 dias)', q(f"SELECT dia, COUNT(DISTINCT aparelho) AS aparelhos, SUM(jogadas) AS jogadas, ROUND(1.0 * SUM(soma_ms) / SUM(jogadas) / 1000, 2) AS media_s FROM ritmo WHERE {FORA} AND dia >= date('now', '-14 days') GROUP BY dia ORDER BY dia"))
# média de cada pessoa (com 20+ jogadas): só os números, sem quem é
lin = q(f"SELECT SUM(jogadas) AS j, SUM(soma_ms) AS s, SUM(rapidas) AS r FROM ritmo WHERE {FORA} GROUP BY aparelho HAVING SUM(jogadas) >= 20")
try:
    med = sorted(x['s'] / x['j'] / 1000 for x in lin if x.get('j'))
    pc = lambda p: round(med[min(len(med) - 1, int(p * len(med)))], 2) if med else None
    faixas = {'ate_3s': 0, '3_a_5s': 0, '5_a_7s': 0, '7_a_10s': 0, '10_a_15s': 0, 'mais_15s': 0}
    for v in med:
        k = 'ate_3s' if v < 3 else '3_a_5s' if v < 5 else '5_a_7s' if v < 7 else '7_a_10s' if v < 10 else '10_a_15s' if v < 15 else 'mais_15s'
        faixas[k] += 1
    add('média por pessoa (20+ jogadas): percentis em segundos', {'pessoas': len(med), 'p10': pc(.1), 'p25': pc(.25), 'p50': pc(.5), 'p75': pc(.75), 'p90': pc(.9), 'faixas': faixas,
        'com_muitas_rapidas_10pct': sum(1 for x in lin if x.get('j') and x['r'] / x['j'] > .1)})
except Exception as e: add('percentis erro', str(e)[:200])
open(OUT, 'a').write('\n'.join(L) + '\n')
