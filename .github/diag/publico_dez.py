# 02/01/2027 (pedido do dono: resumo dos socios depois de 7 dias). So SELECT; so totais saem daqui (nenhum apelido, codigo ou aparelho). Sai criptografado
import json, subprocess, sys, time, collections, datetime
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: L.append('ERRO ' + (r.stderr or r.stdout or '')[-200:]); return []
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000); D = 86400000; M = lambda y, m, d, h=0, mi=0: int(datetime.datetime(y, m, d, h + 4, mi, tzinfo=datetime.timezone.utc).timestamp() * 1000)
dia = lambda t: time.strftime('%m-%d', time.gmtime(t / 1000 - 14400))
DIAS = json.load(open('/tmp/dias.json')); FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND aparelho NOT IN (SELECT aparelho FROM cortesias)"
add('dias por produto', DIAS)
rel = q("SELECT dia, dados FROM relatorios WHERE dia >= '2026-12-04' ORDER BY dia"); o = []
for r in rel:
    d = json.loads(r['dados']); o.append([r['dia'][5:], d.get('pessoas'), d.get('novos'), d.get('partidas'), d.get('socios'), d.get('acabaram'), d['vendas']['n'], d['vendas']['total']])
add('relatorio: dia, aparelhos, novos, partidas, socios, acabaram sem renovar, vendas, R$', o)
ped = q(f"SELECT aparelho, produto, valor, pago_em FROM pedidos WHERE status = 'pago' AND pago_em IS NOT NULL AND {FORA} ORDER BY pago_em")
pl = {p['aparelho']: p for p in q(f"SELECT aparelho, ate, desde, codigo FROM planos WHERE {FORA}")}
np = {n['aparelho']: n for n in q("SELECT aparelho, via, ate_antes, ate, em FROM natal_presente")}
pes = lambda a: pl[a]['codigo'] if a in pl else 'ap:' + str(a)
INI, FIM = M(2026, 12, 25), M(2027, 1, 2)   # 25/12 0h a 01/01 24h, Manaus
# fim do plano de cada pessoa em 25/12 0h, refeito pelas compras (sem presentes do administrador)
fimp, hist = {}, collections.defaultdict(list)
for x in ped: hist[pes(x['aparelho'])].append(x)
def fim_ate(l, t):
    f = 0
    for x in l:
        if x['pago_em'] < t: f = max(f, x['pago_em']) + DIAS.get(x['produto'], 0) * D
    return f
venc = {p: fim_ate(l, INI) for p, l in hist.items()}; venc = {p: f for p, f in venc.items() if INI <= f < FIM}
ren = [p for p in venc if any(x['pago_em'] >= INI for x in hist[p])]
antes = [p for p in hist if p in venc and p not in ren and any(pl[x['aparelho']]['ate'] > A for x in hist[p] if x['aparelho'] in pl)]
pres = [p for p in antes if any(x['aparelho'] in np and np[x['aparelho']]['ate'] == pl.get(x['aparelho'], {}).get('ate') for x in hist[p])]
add('planos pagos que acabavam de 25/12 a 01/01 (pelas compras)', {'pessoas': len(venc), 'pagaram de novo ate agora': len(ren), 'nao pagaram': len(venc) - len(ren), 'nao pagaram mas com tempo valendo agora': len(antes), 'desses, pelo presente de Natal': len(pres)})
add('por dia do fim: [acabavam, pagaram de novo]', {d: [sum(1 for p, f in venc.items() if dia(f) == d), sum(1 for p in ren if dia(venc[p]) == d)] for d in sorted({dia(f) for f in venc.values()})})
prod = lambda p: [x['produto'] for x in hist[p] if x['pago_em'] < INI][-1]
add('por plano que tinham: [acabavam, pagaram de novo]', {k: [sum(1 for p in venc if prod(p) == k), sum(1 for p in ren if prod(p) == k)] for k in sorted({prod(p) for p in venc})})
# compras na semana: novo (nunca tinha pago), renovou com plano valendo, voltou (ja tinha acabado)
def classe(ini, fim):
    c = collections.Counter(); pr = collections.Counter(); val = 0; gente = {}
    for p, l in hist.items():
        for x in l:
            if not (ini <= x['pago_em'] < fim): continue
            a = [y for y in l if y['pago_em'] < x['pago_em']]; f = fim_ate(l, x['pago_em']); k = 'novo' if not a else 'renovou no prazo' if f >= x['pago_em'] - D else 'voltou depois de acabar'
            c[k] += 1; pr[x['produto']] += 1; val += x['valor']; gente.setdefault(p, k)
    return {'compras': dict(c), 'pessoas': dict(collections.Counter(gente.values())), 'produtos': dict(pr), 'reais': round(val, 2)}
for n, i, f in (('25/12 a 01/01 (8 dias)', INI, FIM), ('17/12 a 24/12 (8 dias)', INI - 8 * D, INI), ('09/12 a 16/12 (8 dias)', INI - 16 * D, INI - 8 * D), ('hoje ate agora', FIM, A)): add('compras ' + n, classe(i, f))
# presente de Natal
g = collections.Counter(); vias = collections.Counter(n['via'] for n in np.values())
for a, n in np.items():
    l = [x for x in ped if x['aparelho'] == a]; antes_ = [x for x in l if x['pago_em'] < n['em']]; dep = [x for x in l if x['pago_em'] >= n['em']]
    t = 'passe (ja socio)' if n['via'] == 'passe' else 'ex-socio' if antes_ else 'nunca pagou'
    g[t + ' | total'] += 1
    if dep: g[t + ' | pagou depois'] += 1
    if dep and any(DIAS.get(x['produto'], 0) >= 28 for x in dep): g[t + ' | pagou plano de 1 mes ou mais'] += 1
    if dep and min(x['pago_em'] for x in dep) >= M(2026, 12, 31): g[t + ' | pagou a partir de 31/12'] += 1
add('presente de Natal por via', dict(vias)); add('presente de Natal: quem pagou depois', dict(g))
add('fim do presente', dict(collections.Counter(dia(n['ate'] - 1) for n in np.values())))
# quem joga
ac = q("SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia >= '2026-12-01' AND aparelho NOT LIKE 'teste-%' GROUP BY dia ORDER BY dia"); pa = {x['dia']: x for x in q("SELECT dia, COUNT(*) AS j, SUM(n) AS n FROM partidas_dia WHERE dia >= '2026-12-01' AND aparelho NOT LIKE 'teste-%' GROUP BY dia")}; vv = {x['dia']: x['partidas'] for x in q("SELECT dia, partidas FROM vivo_dia WHERE dia >= '2026-12-01'")}
add('dia, aparelhos, jogaram, partidas por jogador, partidas online', [[x['dia'][5:], x['n'], pa.get(x['dia'], {}).get('j'), pa.get(x['dia'], {}).get('n'), vv.get(x['dia'])] for x in ac])
# socios pagantes ativos e sumidos
jg = {x['aparelho']: x['ultimo'] for x in q("SELECT aparelho, ultimo FROM jogadores WHERE aparelho IN (SELECT aparelho FROM planos)")}
at = collections.defaultdict(list)
for a, p in pl.items():
    if p['ate'] > A and not (a in np and np[a]['ate'] == p['ate'] and (np[a]['ate_antes'] or 0) <= A) and any(x['aparelho'] == a or pes(x['aparelho']) == p['codigo'] for x in hist.get(p['codigo'], [])): at[p['codigo']].append(a)
ul = {c: max([jg.get(a, 0) for a in l] or [0]) for c, l in at.items()}
add('socios pagantes ativos (por codigo): total e ha quantos dias sem abrir', {'total': len(at), '3+ dias': sum(1 for u in ul.values() if A - u >= 3 * D), '5+ dias': sum(1 for u in ul.values() if A - u >= 5 * D), '7+ dias': sum(1 for u in ul.values() if A - u >= 7 * D), '14+ dias': sum(1 for u in ul.values() if A - u >= 14 * D)})
fa = {c: max(pl[a]['ate'] for a in l) for c, l in at.items()}
add('quando acabam os ativos', {'ate 08/01': sum(1 for f in fa.values() if f < M(2027, 1, 9)), '09 a 15/01': sum(1 for f in fa.values() if M(2027, 1, 9) <= f < M(2027, 1, 16)), '16 a 31/01': sum(1 for f in fa.values() if M(2027, 1, 16) <= f < M(2027, 2, 1)), 'fev em diante': sum(1 for f in fa.values() if f >= M(2027, 2, 1))})
add('assinaturas que renovam sozinhas', q("SELECT status, COUNT(*) AS n FROM assinaturas GROUP BY status"))
te = q("SELECT versao, COUNT(*) AS n FROM termos_aceite WHERE aparelho NOT LIKE 'teste-%' GROUP BY versao"); ta = {x['aparelho'] for x in q("SELECT DISTINCT aparelho FROM termos_aceite")}
add('aceite dos Termos por versao', te); add('socios ativos que aceitaram', sum(1 for l in at.values() if any(a in ta for a in l)))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
