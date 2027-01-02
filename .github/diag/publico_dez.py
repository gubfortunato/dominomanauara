# presente de Natal: quem virou socio (tarefa de 04/01). So SELECT, so totais
import json, subprocess, sys, time, collections, datetime
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: L.append('ERRO ' + sql[:60] + ' | ' + (r.stderr or r.stdout or '')[-200:]); return []
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000); D = 86400000; M = lambda y, m, d: int(datetime.datetime(y, m, d, 4, tzinfo=datetime.timezone.utc).timestamp() * 1000)
dia = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t / 1000 - 14400)); FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"

ped = collections.defaultdict(list)
for x in q(f"SELECT aparelho, produto, valor, pago_em FROM pedidos WHERE status = 'pago' AND pago_em IS NOT NULL AND {FORA} ORDER BY pago_em"): ped[x['aparelho']].append(x)
np = [n for n in q("SELECT aparelho, via, ate, em FROM natal_presente") if n['via'] != 'passe' and dia(n['ate'] - 1) in ('2026-12-31', '2027-01-01')]
jog = {x['aparelho']: x['n'] for x in q("SELECT aparelho, COUNT(DISTINCT dia) AS n FROM partidas_dia WHERE dia LIKE '2026-12-%' GROUP BY aparelho")}; ult = {x['aparelho']: x['ultimo'] for x in q("SELECT aparelho, ultimo FROM jogadores WHERE aparelho IN (SELECT aparelho FROM natal_presente)")}
ami = q("SELECT em FROM marcos WHERE chave = 'amigo-inicio'"); ini = ami[0]['em'] if ami else None
c = collections.Counter(); pr = collections.Counter(); pd = collections.Counter()
for n in np:
    l = ped.get(n['aparelho'], []); dep = [x for x in l if x['pago_em'] >= n['em']]; g = 'ex-socio' if len(l) > len(dep) else 'nunca pagou'; h = '5+ dias em dez' if jog.get(n['aparelho'], 0) >= 5 else 'menos de 5 dias'
    c[g + ', ' + h + ' | total'] += 1; c['abriu o jogo depois do fim do presente'] += ult.get(n['aparelho'], 0) > n['ate']
    if dep: c[g + ', ' + h + ' | virou socio'] += 1; pr[dep[0]['produto']] += 1; pd[dia(dep[0]['pago_em'])] += 1; c['depois do Traga um amigo'] += bool(ini and dep[0]['pago_em'] >= ini)
add('presentes que acabaram em 31/12 e 01/01', len(np)); add('grupos', dict(c)); add('por produto', dict(pr)); add('por dia', dict(sorted(pd.items())))
add('funil da folha do fim', q("SELECT passo, SUM(n) AS n FROM funil_uso WHERE passo LIKE 'natal-fim%' OR passo LIKE 'natal-acaba%' OR passo LIKE 'natal-ultimo%' GROUP BY passo"))
add('marco do Traga um amigo', dia(ini) if ini else 'ainda nao lancado'); add('amigo: convites e chegadas', q("SELECT (SELECT COUNT(*) FROM amigo_convite) AS convites, (SELECT COUNT(*) FROM amigo_chegou) AS chegaram, (SELECT COUNT(*) FROM amigo_chegou WHERE pago_em IS NOT NULL) AS viraram"))
add('erros de hoje e ontem', q("SELECT hora, rota, n FROM falhas ORDER BY hora DESC LIMIT 15"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
# rodada 1798898844
