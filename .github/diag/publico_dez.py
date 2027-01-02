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

jg = {x['aparelho']: x for x in q("SELECT aparelho, primeiro, ultimo, partidas FROM jogadores WHERE aparelho IN (SELECT aparelho FROM pedidos WHERE status = 'pago')")}
av = {x['aparelho'] for x in q("SELECT DISTINCT i.aparelho FROM avisos_id i JOIN avisos a ON a.endpoint = i.endpoint")}
def janela(ini, fim, prazo):
    o = collections.Counter(); 
    for p, l in hist.items():
        f = fim_ate(l, ini)
        for x in sorted(l, key=lambda y: y['pago_em']):   # quem comprou dentro da janela e acabou nela tambem conta
            if ini <= x['pago_em'] < fim: break
        if not (ini <= f < fim): continue
        ul = [x for x in l if x['pago_em'] < ini][-1]['produto']; t = 'passe' if ul in ('aps', 'apq') else 'mes' if ul in ('ap1', 'apoio990') else 'longo/assinatura'
        o[t + ' acabaram'] += 1; r = any(ini <= x['pago_em'] <= f + prazo * D for x in l); o[t + ' pagaram'] += r; o['total acabaram'] += 1; o['total pagaram'] += r
    return dict(o)
for n, a, b in (('01 a 08/12', M(2026, 12, 1), M(2026, 12, 9)), ('09 a 16/12', M(2026, 12, 9), M(2026, 12, 17)), ('17 a 24/12', M(2026, 12, 17), M(2026, 12, 25)), ('25/12 a 01/01', INI, FIM)): add('renovacao ate 2 dias depois do fim, ' + n, janela(a, b, 2)); add('renovacao ate 7 dias depois do fim, ' + n, janela(a, b, 7))
nao = [p for p in venc if p not in ren]; u = lambda p: max([jg[x['aparelho']]['ultimo'] for x in hist[p] if x['aparelho'] in jg] or [0]); tem = lambda p: any(x['aparelho'] in av for x in hist[p])
def perfil(ps): return {'n': len(ps), 'abriu ontem ou hoje': sum(1 for p in ps if A - u(p) < 2 * D), 'abriu nos ultimos 7 dias': sum(1 for p in ps if A - u(p) < 7 * D), 'parou antes de acabar o plano (3+ dias antes)': sum(1 for p in ps if u(p) < venc[p] - 3 * D), 'aviso ligado': sum(1 for p in ps if tem(p)), 'com presente valendo': sum(1 for p in ps if p in pres), '1a compra': sum(1 for p in ps if len([x for x in hist[p] if x['pago_em'] < INI]) == 1)}
add('quem nao renovou', perfil(nao)); add('quem renovou', perfil(ren))
nv = [l[0] for p, l in hist.items() if INI <= l[0]['pago_em'] < FIM]; c = collections.Counter()
for x in nv:
    g = jg.get(x['aparelho']); d = (x['pago_em'] - g['primeiro']) / D if g else -1
    c['chegou ao jogo no mesmo dia' if 0 <= d < 1 else 'ate 7 dias antes' if 0 <= d < 7 else '8 a 30 dias' if 0 <= d < 30 else 'mais de 30 dias' if d >= 30 else 'sem registro'] += 1; c['tinha presente'] += x['aparelho'] in np
add('os 50 novos socios: quando chegaram ao jogo', dict(c))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
