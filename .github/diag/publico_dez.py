# numeros do mes para a pagina de empresas (tarefa de 01/02). Trocar o MES abaixo. So SELECT, so totais. Conferencia: dezembro tem que dar 418 por dia, 3.413 no mes, 1.135 partidas, +87 (224 respostas)
MES = '2026-12'
import json, subprocess, sys, time, collections, datetime
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: L.append('ERRO ' + sql[:60] + ' | ' + (r.stderr or r.stdout or '')[-200:]); return []
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000); D = 86400000; M = lambda y, m, d: int(datetime.datetime(y, m, d, 4, tzinfo=datetime.timezone.utc).timestamp() * 1000)
dia = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t / 1000 - 14400)); FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"

y, m = map(int, MES.split('-')); fim = M(y + (m == 12), m % 12 + 1, 1)
d = q(f"SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia LIKE '{MES}-%' GROUP BY dia ORDER BY dia")
add('dias e media de aparelhos por dia', [len(d), round(sum(x['n'] for x in d) / max(1, len(d)), 1)])
add('aparelhos no mes', q(f"SELECT COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia LIKE '{MES}-%'"))
v = q(f"SELECT dia, partidas FROM vivo_dia WHERE dia LIKE '{MES}-%'"); add('dias e media de partidas online por dia', [len(v), round(sum(x['partidas'] for x in v) / max(1, len(v)), 1)])
n = q(f"SELECT COUNT(*) AS n, SUM(nota >= 9) AS p, SUM(nota <= 6) AS r FROM nps WHERE criado < {fim}"); add('NPS ate o fim do mes', [n, round(100 * (n[0]['p'] - n[0]['r']) / max(1, n[0]['n'])) if n else None])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
# rodada 1798898790
