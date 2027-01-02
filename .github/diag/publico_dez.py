# 1o sorteio do Desafio Carnaval (tarefa de 11/01). So SELECT, sem nome de Turma
import json, subprocess, sys, time, collections, datetime
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: L.append('ERRO ' + sql[:60] + ' | ' + (r.stderr or r.stdout or '')[-200:]); return []
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000); D = 86400000; M = lambda y, m, d: int(datetime.datetime(y, m, d, 4, tzinfo=datetime.timezone.utc).timestamp() * 1000)
dia = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t / 1000 - 14400)); FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"

add('sorteios', q("SELECT edicao, semana, vez, em FROM carnaval_sem ORDER BY em DESC LIMIT 5")); add('confrontos por semana (folga = sem adversaria)', q("SELECT edicao, semana, COUNT(*) AS n, SUM(b IS NULL) AS folga, SUM(fechado) AS fechados FROM carnaval_conf GROUP BY edicao, semana"))
add('turmas com 2+ pessoas', q("SELECT COUNT(*) AS n FROM (SELECT turma FROM turma_membros GROUP BY turma HAVING COUNT(*) >= 2)")); add('erros recentes', q("SELECT hora, rota, n FROM falhas ORDER BY hora DESC LIMIT 15"))
add('avisos do Carnaval enviados', q("SELECT chave, em FROM marcos WHERE chave LIKE '%cv:2027%' LIMIT 20"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
# rodada 1798898746
