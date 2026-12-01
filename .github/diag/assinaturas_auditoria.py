# 01/12 (pedido do dono: "controle rígido dos sócios da promoção, para não cobrarmos indevidamente ou de forma errada").
# Auditoria só de leitura: cada assinatura do jogo (tabela assinaturas) comparada com o Asaas (situação, valor, ciclo, próxima
# cobrança, cobranças pagas e as que vão vencer) e com o que foi prometido (preço da promoção nos N primeiros ciclos, depois o
# normal). Aparelho só por resumo; nada muda.
import json, subprocess, hashlib, time, sys, os, urllib.request
OUT = sys.argv[1]
A = int(time.time() * 1000); H = 3600000
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-200:]}]
h = lambda ap: hashlib.sha256(str(ap).encode()).hexdigest()[:8]
dt = lambda t: time.strftime('%d/%m/%y %H:%M', time.gmtime((int(t) - 4 * H) / 1000)) if t else '-'
K = os.environ.get('ASAAS_API_KEY', '')
AS = 'https://api-sandbox.asaas.com/v3' if '_hmlg_' in K else 'https://api.asaas.com/v3'
def asq(path):
    r = urllib.request.Request(AS + path, headers={'access_token': K, 'User-Agent': 'dominomanauara-servidor'})
    try:
        with urllib.request.urlopen(r, timeout=30) as x: return json.loads(x.read().decode())
    except Exception as e: return {'erro': str(e)[:120]}
# os preços (iguais aos do servidor/src/pagamentos.js)
PRECO = {'apm': (12.90, 9.90, 3, 'MONTHLY'), 'ap3': (27.90, 24.90, 1, 'QUARTERLY'), 'ap12': (84.90, 74.90, 1, 'YEARLY')}
L = []
rows = q("SELECT pedido, aparelho, assinatura, cliente, status, criado_em, pago_em, cancelada_em, produto, valor, promo, pagos, reajustada, reajuste_tentado, reajuste_erro FROM assinaturas WHERE aparelho NOT LIKE 'teste-%' ORDER BY criado_em")
planos = {r['aparelho']: r for r in q("SELECT aparelho, ate FROM planos")}
L.append(f'== agora {dt(A)} · assinaturas no jogo: {len(rows)} · por situação: ' + json.dumps({s: sum(1 for r in rows if r.get("status") == s) for s in sorted({r.get("status") for r in rows})}, ensure_ascii=False))
alertas = {}
def alerta(k, txt): alertas.setdefault(k, 0); alertas[k] += 1; return f'  !! {txt}'
porAp = {}
for r in rows:
    if r.get('status') in ('ativa',): porAp.setdefault(r['aparelho'], []).append(r['pedido'])
vistos = set()
for r in rows:
    if r.get('status') in ('aberta', 'desistiu') and not r.get('assinatura'): continue   # checkout que não foi pago
    norm, promo_v, vezes, ciclo = PRECO.get(r['produto'], (None, None, 0, None))
    linhas = [f"-- {h(r['aparelho'])} · {r['produto']} · nosso: {r['status']} · criada {dt(r['criado_em'])} · paga {dt(r['pago_em'])} · valor {r['valor']} · promo {r['promo']} · pagos {r['pagos']} · reajustada {dt(r['reajustada'])}{' · ERRO: ' + str(r['reajuste_erro']) if r.get('reajuste_erro') else ''} · plano até {dt((planos.get(r['aparelho']) or {}).get('ate'))}"]
    sub = r.get('assinatura')
    if not sub:
        linhas.append(alerta('sem id da assinatura do Asaas', 'sem o id da assinatura do Asaas: não dá para reajustar nem cancelar daqui'))
        L.extend(linhas); continue
    vistos.add(sub)
    s = asq('/subscriptions/' + sub)
    if s.get('erro') or not s.get('id'):
        linhas.append(alerta('assinatura não achada no Asaas', f"assinatura não achada no Asaas: {s.get('erro') or s.get('errors')}")); L.extend(linhas); continue
    pg = asq(f'/subscriptions/{sub}/payments?limit=50').get('data', [])
    pagas = [p for p in pg if p.get('status') in ('CONFIRMED', 'RECEIVED', 'RECEIVED_IN_CASH')]
    pend = [p for p in pg if p.get('status') in ('PENDING', 'OVERDUE', 'AWAITING_RISK_ANALYSIS')]
    estornos = [p for p in pg if p.get('status') in ('REFUNDED', 'REFUND_REQUESTED', 'CHARGEBACK_REQUESTED', 'CHARGEBACK_DISPUTE')]
    linhas.append(f"   Asaas: {s.get('status')}{' (apagada)' if s.get('deleted') else ''} · valor {s.get('value')} · ciclo {s.get('cycle')} · próxima {s.get('nextDueDate')} · pagas {len(pagas)} {[(p.get('value'), (p.get('paymentDate') or p.get('confirmedDate') or '')[:10]) for p in pagas]} · a vencer {[(p.get('value'), p.get('dueDate'), p.get('status')) for p in pend]}{' · estornos ' + str([(p.get('value'), p.get('status')) for p in estornos]) if estornos else ''}")
    ativa_asaas = s.get('status') == 'ACTIVE' and not s.get('deleted')
    if norm is None: L.extend(linhas); continue
    # o que foi prometido: as primeiras "promo" cobranças com o preço da promoção (se entrou na promoção), depois o normal
    entrou = (r.get('promo') or 0) > 0 or abs((r.get('valor') or 0) - promo_v) < .005
    n_promo = (r.get('promo') or (vezes if entrou else 0))
    for i, p in enumerate(sorted(pagas, key=lambda p: p.get('dueDate') or '')):
        esperado = promo_v if (entrou and i < n_promo) else norm
        if abs(float(p.get('value') or 0) - esperado) > .005:
            linhas.append(alerta('cobrança paga com valor diferente do prometido', f"{i + 1}ª cobrança paga: {p.get('value')} (o prometido era {esperado})"))
    prox_i = len(pagas)   # a próxima cobrança é a (pagas + 1)ª
    esperado_prox = promo_v if (entrou and prox_i < n_promo) else norm
    if ativa_asaas:
        if abs(float(s.get('value') or 0) - esperado_prox) > .005:
            linhas.append(alerta('valor da próxima cobrança errado no Asaas', f"próxima cobrança ({prox_i + 1}ª) vai sair por {s.get('value')}; o certo é {esperado_prox}"))
        for p in pend:
            if abs(float(p.get('value') or 0) - esperado_prox) > .005:
                linhas.append(alerta('cobrança a vencer com valor errado', f"cobrança a vencer em {p.get('dueDate')} está em {p.get('value')}; o certo é {esperado_prox}"))
        if r['status'] in ('cancelada', 'desistiu'):
            linhas.append(alerta('cancelada no jogo e ativa no Asaas', 'cancelada no jogo, mas ATIVA no Asaas: vai cobrar'))
        if s.get('cycle') != ciclo:
            linhas.append(alerta('ciclo diferente', f"ciclo no Asaas {s.get('cycle')}, o produto é {ciclo}"))
    elif r['status'] == 'ativa':
        linhas.append(alerta('ativa no jogo e parada no Asaas', f"ativa no jogo, mas {s.get('status')}{' apagada' if s.get('deleted') else ''} no Asaas (não vai renovar)"))
    if r['pagos'] != len(pagas):
        linhas.append(alerta('contagem de pagas diferente', f"o jogo conta {r['pagos']} pagas; o Asaas tem {len(pagas)}"))
    L.extend(linhas)
# mais de uma assinatura ativa no mesmo aparelho (cobrança dobrada)
for ap, ps in porAp.items():
    if len(ps) > 1: L.append(alerta('mais de uma assinatura ativa no mesmo aparelho', f"{h(ap)} tem {len(ps)} assinaturas ativas no jogo"))
# no Asaas, assinaturas ativas do jogo que o jogo não conhece (pelo nome do item / descrição)
desconhecidas = []
off = 0
while off < 1000:
    j = asq(f'/subscriptions?status=ACTIVE&limit=100&offset={off}')
    for s in j.get('data', []):
        if s.get('id') in vistos or s.get('deleted'): continue
        d = str(s.get('description') or '')
        if 'omin' in d or s.get('checkoutSession'): desconhecidas.append((s.get('value'), s.get('cycle'), s.get('nextDueDate'), d[:40], 'checkout' if s.get('checkoutSession') else '-'))
    if not j.get('hasMore'): break
    off += 100
if desconhecidas: L.append(alerta('assinatura ativa no Asaas que o jogo não conhece', f'assinaturas ativas no Asaas sem par no jogo: {desconhecidas}'))
L.insert(1, '== ALERTAS: ' + (json.dumps(alertas, ensure_ascii=False) if alertas else 'nenhum'))
open(OUT, 'a').write('\n'.join(L) + '\n')
