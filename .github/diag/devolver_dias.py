# 09/12 (autorizado pelo dono: "Sim" para devolver os dias): UMA correção. Dois sócios trouxeram o plano de outro celular
# tendo comprado de novo no novo, e ficaram só com o maior dos dois (a 3.62.62 corrigiu isso para frente). Aqui o plano de
# quem tem MENOS tempo do que pagou volta para o fim certo (a soma dos pagamentos). Travas: só mexe se forem exatamente 2
# casos, cada um com 5 a 11 dias a menos, plano valendo e sem presente; senão não escreve nada. Sai criptografado.
import json, subprocess, sys, time, datetime
OUT = sys.argv[1]; DIAS = json.load(open(sys.argv[2])); L = []
def w(*a): L.append(' '.join(str(x) for x in a))
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]
    except Exception: return {'erro': (r.stderr or r.stdout or '')[-300:]}
A = int(time.time() * 1000); DIA = 86400000; MAN = 4 * 3600000
dm = lambda t: datetime.datetime.fromtimestamp((t - MAN) / 1000, datetime.timezone.utc).strftime('%d/%m/%Y %H:%M')
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM cortesias) AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
ped = q(f"SELECT aparelho, produto, valor, pago_em FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL AND {FORA} ORDER BY pago_em").get('results') or []
pl = {r['aparelho']: r for r in (q(f"SELECT aparelho, ate FROM planos WHERE ate > {A} AND {FORA}").get('results') or [])}
pres = {r['aparelho'] for r in (q("SELECT DISTINCT aparelho FROM presentes_dono WHERE tirado IS NULL").get('results') or [])}
nom = {r['aparelho']: r['nome'] for r in (q("SELECT aparelho, nome FROM jogadores_nome").get('results') or [])}
por = {}
for p in ped: por.setdefault(p['aparelho'], []).append(p)
cand = []
for ap, ps in por.items():
    if ap not in pl or ap in pres: continue
    fim, ok = 0, True
    for p in ps:
        d = DIAS.get(p['produto']) or 0
        if not d or not p['pago_em']: ok = False; break
        fim = max(fim, p['pago_em']) + d * DIA
    if not ok: continue
    dd = (fim - pl[ap]['ate']) / DIA
    if dd > 1: cand.append((ap, pl[ap]['ate'], fim, dd))
w('== devolver dias, agora', dm(A)); w('casos achados:', len(cand), [(nom.get(c[0]), round(c[3], 1)) for c in cand])
if len(cand) != 2 or not all(5 <= c[3] <= 11 for c in cand):
    w('NADA ALTERADO: os casos não são os 2 esperados (5 a 11 dias cada).')
else:
    for ap, ate, fim, dd in cand:
        r = q(f"UPDATE planos SET ate = {fim} WHERE aparelho = '{ap}' AND ate = {ate}")
        ch = ((r.get('meta') or {}).get('changes')) if isinstance(r, dict) else None
        depois = (q(f"SELECT ate FROM planos WHERE aparelho = '{ap}'").get('results') or [{}])[0].get('ate')
        w(nom.get(ap), '| antes', dm(ate), '| depois', dm(depois or 0), f'| +{dd:.1f} dias', '| linhas alteradas', ch)
open(OUT, 'a').write('\n'.join(L) + '\n')
