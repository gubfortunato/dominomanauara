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
COM = "strftime('%s','2026-12-21 21:46:00')*1000"
FIM = "strftime('%s','2027-01-01 04:00:00')*1000"
FP = FORA.replace('aparelho', 'p.aparelho', 1)
BASE = f"""WITH ult AS (SELECT aparelho, produto, valor, pago_em, ROW_NUMBER() OVER (PARTITION BY aparelho ORDER BY pago_em DESC) AS k FROM pedidos WHERE status='pago'),
 v AS (SELECT p.aparelho, p.ate, COALESCE(u.produto,'sem pagamento') AS produto, u.valor AS valor, (SELECT MAX(a.status='ativa') FROM assinaturas a WHERE a.aparelho=p.aparelho) AS ativa,
  (SELECT COUNT(*) FROM pedidos x WHERE x.aparelho=p.aparelho AND x.status='pago' AND x.produto IN ('ap1','apm')) AS mensais
  FROM planos p LEFT JOIN ult u ON u.aparelho=p.aparelho AND u.k=1 WHERE p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos))"""
DIA = 86400000
dias = json.load(open('/tmp/dias.json'))
F2 = "aparelho NOT LIKE 'teste-%'"
dono = {r['aparelho'] for r in q("SELECT aparelho FROM dono_aparelhos")}
PL = q("SELECT p.aparelho, p.ate, p.desde, n.numero FROM planos p LEFT JOIN socio_numeros n ON n.codigo=p.codigo WHERE p.aparelho NOT LIKE 'teste-%'")
PD = q("SELECT aparelho, produto, valor, pago_em, status FROM pedidos WHERE pago_em IS NOT NULL ORDER BY pago_em")
G1 = q("SELECT aparelho, tipo, dias, ate FROM presentes"); G2 = q("SELECT aparelho, tipo, ate_antes, ate, em, tirado FROM presentes_dono"); G3 = q("SELECT aparelho FROM cortesias"); G4 = q("SELECT aparelho, via, ate FROM natal_presente")
cor = {r['aparelho'] for r in G3}
from collections import Counter, defaultdict
pp = defaultdict(list); [pp[r['aparelho']].append(r) for r in PD]
g1 = defaultdict(list); [g1[r['aparelho']].append(r) for r in G1]
g2 = defaultdict(list); [g2[r['aparelho']].append(r) for r in G2]
g4 = {r['aparelho']: r for r in G4}
dt = lambda t: time.strftime('%d/%m/%Y %H:%M', time.gmtime((t - 4*3600000)/1000)) if t else None
ok = Counter(); fora = []
at = [r for r in PL if (r['ate'] or 0) > A]
for r in at:
    ap = r['aparelho']; ate = r['ate']
    if ap in dono or ap in cor: ok['dono ou cortesia'] += 1; continue
    t = 0; pagos = [x for x in pp[ap] if x['status'] == 'pago']
    for x in pagos: t = max(t, x['pago_em']) + (dias.get(x['produto']) or 0) * DIA
    if any(x['tipo'] == 'fundador' for x in g1[ap]) and ate <= max(1825470000000, t) + 2*DIA + (t > A) * 400*DIA: ok['presente de fundador (1 ano)'] += 1; continue
    if t > A and ate <= t + 2*DIA: ok['pagamento em dia'] += 1; continue
    gg = [x for x in g2[ap] if not x['tirado'] and x['ate'] >= ate - DIA]
    if gg: ok['presente dado pelo dono'] += 1; fora.append({'caso': 'presente do dono', 'num': r['numero'], 'ate': dt(ate), 'tipo': gg[-1]['tipo'], 'em': dt(gg[-1]['em'])}); continue
    if ap in g4: ok['presente de fim de ano'] += 1; continue
    ok['CONFERIR'] += 1; fora.append({'caso': 'CONFERIR', 'num': r['numero'], 'ate': dt(ate), 'pago_ate': dt(t), 'pagos': [(x['produto'], dt(x['pago_em'])) for x in pagos], 'g1': [(x['tipo'], x['dias']) for x in g1[ap]], 'g2': [(x['tipo'], dt(x['ate']), dt(x['tirado'])) for x in g2[ap]], 'dev': [x['status'] for x in pp[ap] if x['status'] != 'pago']})
add('ativos agora: por que continuam', [dict(total=len(at), **ok)]); add('casos', fora or [{'nenhum': 1}])
dev = {r['aparelho'] for r in q("SELECT DISTINCT aparelho FROM pedidos WHERE status IN ('devolvido','estornado','cancelado') AND pago_em IS NOT NULL")}
add('devolvidos ainda ativos', [{'n': len([r for r in at if r['aparelho'] in dev and not [x for x in pp[r['aparelho']] if x['status']=='pago']])}])
# os vencidos: o uso depois do vencimento passa do limite gratis?
ve = {r['aparelho']: r for r in PL if 0 < (r['ate'] or 0) <= A and r['aparelho'] not in dono and r['aparelho'] not in cor}
diaM = lambda t: time.strftime('%Y-%m-%d', time.gmtime((t - 4*3600000)/1000))
lim = q("SELECT dia, aparelho, mesas, partidas FROM limites WHERE dia >= '2026-11-20'"); pdia = q("SELECT dia, aparelho, n FROM partidas_dia WHERE dia >= '2026-11-20'"); off = q("SELECT dia, aparelho, n FROM offline_uso WHERE dia >= '2026-11-20'")
def dep(L, k):
    c = Counter()
    for x in L:
        r = ve.get(x['aparelho'])
        if r and x['dia'] > diaM(r['ate']): c[x[k]] += 1
    return dict(sorted(c.items(), reverse=True))
add('vencidos', [{'n': len(ve), 'jogaram_online_depois': len({x['aparelho'] for x in pdia if x['aparelho'] in ve and x['dia'] > diaM(ve[x['aparelho']]['ate'])}), 'offline_depois': len({x['aparelho'] for x in off if x['aparelho'] in ve and x['dia'] > diaM(ve[x['aparelho']]['ate'])})}])
add('dias-pessoa depois de vencer: limites.partidas', [dep(lim, 'partidas')]); add('partidas_dia.n', [dep(pdia, 'n')]); add('offline n', [dep(off, 'n')])
soc = {r['aparelho'] for r in PL}
c = Counter(x['n'] for x in pdia if x['aparelho'] not in soc and x['dia'] >= '2026-12-08'); add('comparacao: quem nunca foi socio, partidas_dia.n desde 08/12', [dict(sorted(c.items(), reverse=True))])
c = Counter(x['n'] for x in off if x['aparelho'] not in soc and x['dia'] >= '2026-12-08'); add('comparacao offline', [dict(sorted(c.items(), reverse=True))])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
