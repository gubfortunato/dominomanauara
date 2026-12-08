# 08/12 (dono, só diagnóstico; só GET e SELECT): de onde pode vir a diferença de 12 pagamentos de dezembro. O que o Asaas
# conta como "recebido em dezembro" (data do crédito) e não é venda de dezembro no jogo, e as cobranças de dezembro que
# não foram pagas (renovação recusada, vencida, estornada). Sai criptografado.
import json, os, subprocess, sys, time, urllib.request, urllib.parse, datetime
OUT = sys.argv[1]; L = []
def w(*a): L.append(' '.join(str(x) for x in a))
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
K = os.environ.get('ASAAS_API_KEY', '')
AS = 'https://api-sandbox.asaas.com/v3' if '_hmlg_' in K else 'https://api.asaas.com/v3'
def get(path):
    r = urllib.request.Request(AS + path, headers={'access_token': K, 'User-Agent': 'dominomanauara-servidor'})
    try:
        with urllib.request.urlopen(r, timeout=40) as x: return x.status, json.loads(x.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read().decode() or '{}')
        except Exception: return e.code, {}
    except Exception as e: return 0, {'erro': str(e)[:120]}
def todas(path, maxi=40):
    out, off = [], 0
    for _ in range(maxi):
        st, j = get(path + ('&' if '?' in path else '?') + f'limit=100&offset={off}')
        if st != 200: w('  (erro', st, str(j)[:200], ')'); break
        out += j.get('data') or []
        if not j.get('hasMore'): break
        off += 100
    return out
A = int(time.time() * 1000)
dm = lambda t: datetime.datetime.utcfromtimestamp((t - 4 * 3600000) / 1000).strftime('%d/%m %H:%M') if t else '-'
w('== diferença de dezembro, agora', dm(A))
SEM = "NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.ate = p.ate AND g.tirado IS NULL AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago'))"
w('planos valendo fora da conta: cortesias / presentes do dono sem pagamento / no total (com eles):', json.dumps(q(f"""SELECT
  (SELECT COUNT(*) FROM planos p WHERE ate > {A} AND aparelho IN (SELECT aparelho FROM cortesias)) AS cortesias,
  (SELECT COUNT(*) FROM planos p WHERE ate > {A} AND aparelho NOT IN (SELECT aparelho FROM cortesias) AND NOT ({SEM})) AS presentes_dono,
  (SELECT COUNT(*) FROM planos p WHERE ate > {A}) AS todos_valendo""")))
ped = q("SELECT id, checkout, produto, valor, status, criado_em, pago_em FROM pedidos WHERE criado_em > 1792800000000")
porCk = {p['checkout']: p for p in ped if p.get('checkout')}
ass = q("SELECT pedido, assinatura, status, produto, criado_em, cancelada_em, pagos FROM assinaturas WHERE assinatura IS NOT NULL")
assSub = {a['assinatura']: a for a in ass}
pays = todas('/payments?dateCreated%5Bge%5D=2026-10-01')
w('cobranças na conta criadas desde 01/10:', len(pays))
OKS = ('CONFIRMED', 'RECEIVED', 'RECEIVED_IN_CASH')
# (a) creditadas em dezembro (paymentDate) e confirmadas antes: cartão de novembro que cai na conta em dezembro (D+30)
a = [p for p in pays if p.get('status') in OKS and str(p.get('paymentDate') or '') >= '2026-12-01' and str(p.get('confirmedDate') or '9999') < '2026-12-01']
w('\n(a) recebidas em dezembro pela data do crédito, mas pagas/confirmadas em novembro (cartão D+30):', len(a), '· R$', round(sum(float(p['value']) for p in a), 2), '· líquido R$', round(sum(float(p.get('netValue') or 0) for p in a), 2))
for p in sorted(a, key=lambda x: str(x.get('paymentDate'))):
    pe = porCk.get(p.get('checkoutSession')) if p.get('checkoutSession') else None
    sa = assSub.get(p.get('subscription')) if p.get('subscription') else None
    onde = f"pedido {pe['id']} {pe['produto']} {pe['status']} {dm(pe['pago_em'])}" if pe else f"assinatura {sa['produto']} ({sa['status']})" if sa else 'sem pedido no jogo'
    w('  ', p['id'], p.get('billingType'), 'R$', p['value'], 'confirmada', p.get('confirmedDate'), 'crédito', p.get('paymentDate'), '|', onde)
# (b) quanto o Asaas mostra como recebido em dezembro (pela data do crédito) x vendido em dezembro (pela confirmação)
pd_ = [p for p in pays if p.get('status') in OKS and str(p.get('paymentDate') or '') >= '2026-12-01']
cf = [p for p in pays if p.get('status') in OKS and str(p.get('confirmedDate') or p.get('paymentDate') or '') >= '2026-12-01']
cc = [p for p in cf if p.get('status') == 'CONFIRMED' and not p.get('paymentDate')]
w('\n(b) Asaas, dezembro: pela data do crédito (paymentDate)', len(pd_), '| pela confirmação', len(cf), '| confirmadas no cartão que ainda não caíram (vão cair em janeiro)', len(cc), '· R$', round(sum(float(p['value']) for p in cc), 2))
# (c) cobranças com vencimento em dezembro que não foram pagas (renovação no cartão recusada, vencida, estornada, apagada)
c = [p for p in pays if '2026-12-01' <= str(p.get('dueDate') or '') <= '2026-12-31' and (p.get('deleted') or p.get('status') not in OKS)]
w('\n(c) vencimento em dezembro e NÃO pagas:', len(c))
por = {}
for p in c:
    k = ('apagada ' if p.get('deleted') else '') + str(p.get('status')); por[k] = por.get(k, 0) + 1
w('   por situação:', json.dumps(por))
for p in sorted(c, key=lambda x: str(x.get('dueDate'))):
    sa = assSub.get(p.get('subscription')) if p.get('subscription') else None
    pe = porCk.get(p.get('checkoutSession')) if p.get('checkoutSession') else None
    if not sa and not pe and 'Dominó Manauara' not in str(p.get('description') or ''): continue   # outra conta (alug+)
    onde = f"assinatura {sa['produto']} criada {dm(sa['criado_em'])}, no jogo: {sa['status']}{(' em ' + dm(sa['cancelada_em'])) if sa.get('cancelada_em') else ''}, pagos {sa['pagos']}" if sa else f"pedido {pe['id']} {pe['produto']} {pe['status']}" if pe else 'nome do jogo, sem pedido'
    w('  ', p['id'], p.get('billingType'), 'R$', p['value'], 'vence', p.get('dueDate'), '|', p.get('status'), '(apagada)' if p.get('deleted') else '', '|', onde)
# (d) estornos e contestações a partir de dezembro
d = [p for p in pays if p.get('status') in ('REFUNDED', 'REFUND_REQUESTED', 'REFUND_IN_PROGRESS', 'CHARGEBACK_REQUESTED', 'CHARGEBACK_DISPUTE', 'AWAITING_CHARGEBACK_REVERSAL') and str(p.get('dateCreated') or '') >= '2026-11-01']
w('\n(d) estornos/contestações (criadas desde 01/11):', len(d), json.dumps([[p['id'], p['status'], p['value'], p.get('dateCreated')] for p in d]))
# (e) o jogo: pedidos pagos em dezembro pela hora de Manaus x de Brasília (a meia-noite do dia 1º é 23h em Manaus)
w('\n(e) jogo, pagos desde 01/12 00h Manaus:', json.dumps(q("SELECT COUNT(*) AS n FROM pedidos WHERE status = 'pago' AND pago_em >= 1796097600000")), '| desde 01/12 00h Brasília:', json.dumps(q("SELECT COUNT(*) AS n FROM pedidos WHERE status = 'pago' AND pago_em >= 1796094000000")))
open(OUT, 'a').write('\n'.join(L) + '\n')
