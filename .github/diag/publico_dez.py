# 08/12 (dono, só diagnóstico: nada é alterado no Asaas nem no banco; só leituras GET e SELECT).
# (1) a contagem de sócios de cada painel, no mesmo instante; (2) os pagamentos de dezembro no Asaas e se entraram no jogo;
# (3) as assinaturas com valor fora do prometido depois da promoção. Sai criptografado (a saída tem apelidos).
import json, os, subprocess, sys, time, urllib.request, urllib.parse, hashlib, datetime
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
h8 = lambda s: hashlib.sha256(str(s).encode()).hexdigest()[:8]
A = int(time.time() * 1000); DIA = 86400000
dm = lambda t: datetime.datetime.utcfromtimestamp((t - 4 * 3600000) / 1000).strftime('%d/%m %H:%M') if t else '-'
SEM = "aparelho NOT IN (SELECT aparelho FROM cortesias) AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = planos.aparelho AND g.ate = planos.ate AND g.tirado IS NULL AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago'))"
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"

# ---------------- (1) os painéis, agora ----------------
w('== (1) sócios por painel, agora', dm(A))
w('Pagamentos > "planos ativos" (aparelhos):', json.dumps(q(f"SELECT COUNT(*) AS n FROM planos WHERE ate > {A} AND {SEM}")))
w('Números e Relatório do dia (códigos distintos / aparelhos):', json.dumps(q(f"SELECT COUNT(DISTINCT codigo) AS codigos, COUNT(*) AS aparelhos FROM planos WHERE ate > {A} AND {SEM}")))
w('  ...sem teste- e sem aparelhos do dono:', json.dumps(q(f"SELECT COUNT(DISTINCT codigo) AS codigos, COUNT(*) AS aparelhos FROM planos WHERE ate > {A} AND {SEM} AND {FORA}")))
w('  cortesias valendo / presentes do dono sem pagamento valendo / presentes fundador valendo:', json.dumps(q(f"""SELECT
  (SELECT COUNT(*) FROM planos WHERE ate > {A} AND aparelho IN (SELECT aparelho FROM cortesias)) AS cortesias,
  (SELECT COUNT(*) FROM planos WHERE ate > {A} AND aparelho NOT IN (SELECT aparelho FROM cortesias) AND NOT ({SEM})) AS presentes_dono,
  (SELECT COUNT(*) FROM planos p WHERE ate > {A} AND {SEM} AND EXISTS (SELECT 1 FROM presentes r WHERE r.aparelho = p.aparelho AND r.tipo = 'fundador')) AS fundadores,
  (SELECT COUNT(*) FROM planos p WHERE ate > {A} AND {SEM} AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago')) AS ativos_sem_pedido_pago_no_aparelho,
  (SELECT COUNT(*) FROM planos p WHERE ate > {A} AND {SEM} AND NOT EXISTS (SELECT 1 FROM pedidos d JOIN planos x ON x.aparelho = d.aparelho WHERE x.codigo = p.codigo AND d.status = 'pago')) AS ativos_sem_pedido_pago_no_codigo""")))
# a lista "Sócios da Calçada" (só as 300 mais recentes)
lst = q(f"""SELECT a.aparelho, (SELECT ate FROM planos p WHERE p.aparelho = a.aparelho) AS ate,
  (SELECT desde FROM planos p WHERE p.aparelho = a.aparelho) AS desde,
  (SELECT MAX(pago_em) FROM pedidos d WHERE d.aparelho = a.aparelho AND d.status = 'pago') AS ultimo,
  (SELECT 1 FROM cortesias c WHERE c.aparelho = a.aparelho) AS cortesia,
  (SELECT 1 FROM presentes_dono g WHERE g.aparelho = a.aparelho AND g.tirado IS NULL AND g.ate = (SELECT ate FROM planos p WHERE p.aparelho = a.aparelho) AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago')) AS presente
  FROM (SELECT aparelho FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL AND aparelho <> '' UNION SELECT aparelho FROM planos) a""")
if lst and 'erro' not in lst[0]:
    lst.sort(key=lambda x: -(x['ultimo'] if x['ultimo'] is not None else (x['desde'] or 0)))
    at = lambda x: x['ate'] and x['ate'] > A and not x['cortesia'] and not x['presente']
    w('Lista "Sócios da Calçada": linhas no total', len(lst), '| ativos em todas', sum(1 for x in lst if at(x)), '| ativos nas 300 que o painel mostra', sum(1 for x in lst[:300] if at(x)), '| ativos que ficam de fora (depois da 300ª)', sum(1 for x in lst[300:] if at(x)))
else: w('lista: erro', str(lst)[:300])
# Crescimento: "Sócios pagantes agora" (refaz a conta do painel: faixas de tempo pelos pedidos pagos de cada aparelho)
DIAS = {'apm': 31, 'ap3': 92, 'ap12': 366, 'ap1': 31, 'ap3u': 92, 'ap12u': 366, 'aps': 7, 'apq': 15, 'apoio990': 31, 'apoio1990': 92, 'apoio2990': 183, 'apoio5': 31, 'apoio12': 92, 'apoio40': 366, 'mensal': 31, 'anual': 366}
def dur(prod, valor):
    if prod == 'livre': import math; m = int((float(valor or 0) + 1e-9) // 5); return math.ceil(m * 30.5) or 31
    return DIAS.get(prod, 31)
pg = q("SELECT aparelho, produto, valor, pago_em FROM pedidos WHERE status = 'pago' AND pago_em IS NOT NULL AND aparelho IS NOT NULL AND aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM cortesias) AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) ORDER BY pago_em")
if pg and 'erro' not in pg[0]:
    por = {}
    for p in pg: por.setdefault(p['aparelho'], []).append(p)
    fx = []
    for ap, l in por.items():
        ini, fim = None, 0
        for p in l:
            d = dur(p['produto'], p['valor']) * DIA
            if ini is not None and p['pago_em'] <= fim: fim += d
            else:
                if ini is not None: fx.append((ini, fim, ap))
                ini, fim = p['pago_em'], p['pago_em'] + d
        if ini is not None: fx.append((ini, fim, ap))
    cres = {f[2] for f in fx if f[0] <= A < f[1]}
    w('Crescimento > "Sócios pagantes agora" (aparelhos com tempo pago pelas contas dos pedidos):', len(cres))
    # quem está num e não no outro
    pl = q(f"SELECT aparelho, codigo, ate FROM planos WHERE ate > {A} AND {SEM} AND {FORA}")
    plA = {x['aparelho'] for x in pl if 'aparelho' in x}
    w('  no Crescimento e sem plano valendo:', len(cres - plA), '| com plano valendo e fora do Crescimento:', len(plA - cres))
    # por quê fica fora do Crescimento: o tempo do plano é maior que a soma dos pedidos (trazido de outro aparelho, presente, ajuste)
    sem_ped = [x for x in pl if x['aparelho'] not in por]
    w('    desses, aparelhos sem nenhum pedido pago (plano trazido de outro aparelho pelo código, fundador ou presente):', len(sem_ped))
else: w('crescimento: erro', str(pg)[:300])
w('Relatório do dia: mesma conta de Números (códigos distintos), no horário em que o relatório sai.')

# ---------------- (2) pagamentos de dezembro ----------------
w('\n== (2) pagamentos de dezembro no Asaas x jogo')
if not K: w('sem chave do Asaas'); open(OUT, 'a').write('\n'.join(L) + '\n'); sys.exit()
ped = q("SELECT id, checkout, produto, valor, status, criado_em, pago_em, aparelho FROM pedidos WHERE criado_em > 1792800000000")   # desde 24/10
ass = q("SELECT pedido, aparelho, checkout, assinatura, status, criado_em, pago_em, cancelada_em, produto, valor, promo, pagos, reajustada, reajuste_tentado, reajuste_erro FROM assinaturas WHERE aparelho NOT LIKE 'teste-%'")
porCk = {p['checkout']: p for p in ped if p.get('checkout')}
porId = {p['id']: p for p in ped}
assSub = {a['assinatura']: a for a in ass if a.get('assinatura')}
assCk = {a['checkout']: a for a in ass if a.get('checkout')}
ev = q("SELECT date((recebido_em - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM eventos_asaas WHERE recebido_em > 1795000000000 GROUP BY dia ORDER BY dia")
w('avisos (webhooks) do Asaas recebidos por dia (Manaus):', json.dumps(ev))
st, wh = get('/webhooks')
for x in (wh.get('data') or []) if isinstance(wh, dict) else []:
    w('webhook:', json.dumps({k: x.get(k) for k in ('name', 'url', 'enabled', 'interrupted', 'apiVersion', 'sendType')} | {'eventos': len(x.get('events') or []), 'tem_checkout_paid': 'CHECKOUT_PAID' in (x.get('events') or []), 'tem_payment_received': 'PAYMENT_RECEIVED' in (x.get('events') or [])}, ensure_ascii=False))
if st != 200: w('webhooks: status', st, str(wh)[:200])
pays = todas('/payments?dateCreated%5Bge%5D=2026-10-25')
w('cobranças criadas desde 25/10 na conta (jogo + alug+):', len(pays))
OKS = ('CONFIRMED', 'RECEIVED', 'RECEIVED_IN_CASH')
dez = []
for p in pays:
    if p.get('deleted') or p.get('status') not in OKS: continue
    d = p.get('confirmedDate') or p.get('paymentDate') or p.get('clientPaymentDate') or ''
    if str(d) >= '2026-12-01': dez.append(p)
w('pagas/confirmadas em dezembro (confirmedDate ou paymentDate a partir de 01/12):', len(dez))
subs_cache = {}
def sub(sid):
    if sid not in subs_cache: subs_cache[sid] = get('/subscriptions/' + urllib.parse.quote(sid))[1]
    return subs_cache[sid]
res = {}
linhas = []
for p in sorted(dez, key=lambda x: str(x.get('confirmedDate') or x.get('paymentDate'))):
    ck, sid, ext = p.get('checkoutSession'), p.get('subscription'), bool(p.get('externalReference'))
    desc = str(p.get('description') or '')
    jogo = 'Dominó Manauara' in desc or (ck and ck in porCk) or (sid and sid in assSub)
    ev_ = '?'
    if sid:
        a = assSub.get(sid)
        if not a:
            s = sub(sid); sck = s.get('checkoutSession') if isinstance(s, dict) else None
            a2 = assCk.get(sck) if sck else None
            if a2: ev_ = f"assinatura do jogo NÃO LIGADA no banco (o checkout {h8(sck)} é do pedido {a2['pedido']}, status {a2['status']}, assinatura no banco: {a2['assinatura'] or 'vazia'})"; jogo = True
            elif 'Dominó Manauara' in desc or 'Dominó Manauara' in str(s.get('description') or ''): ev_ = 'assinatura com nome do jogo, sem pedido/assinatura no banco'; jogo = True
            else: ev_ = 'não é do jogo (assinatura desconhecida: alug+)' + (' · tem referência externa' if ext else '')
        else:
            pa = porId.get(a['pedido'])
            renov = [x for x in ped if x.get('checkout') == 'pay:' + str(p.get('id'))]
            prim = str(p.get('dueDate') or '')[:10] <= datetime.datetime.utcfromtimestamp((a['criado_em'] + 3 * DIA - 3 * 3600000) / 1000).strftime('%Y-%m-%d')
            if renov: ev_ = f"entrou (renovação, pedido {renov[0]['id']} pago {dm(renov[0]['pago_em'])})"
            elif prim and pa and pa['status'] == 'pago': ev_ = f"entrou (1ª cobrança da assinatura, pedido {pa['id']} pago {dm(pa['pago_em'])})"
            elif prim: ev_ = f"NÃO ENTROU: 1ª cobrança, pedido {a['pedido']} está '{pa and pa['status']}' (aviso não chegou ou não ligou)"
            else: ev_ = f"NÃO ENTROU: renovação sem pedido 'pay:' (aviso PAYMENT_* não chegou ou falhou) · assinatura {a['status']}, pagos {a['pagos']}"
    elif ck:
        pe = porCk.get(ck)
        if pe and pe['status'] == 'pago': ev_ = f"entrou (pedido {pe['id']} {pe['produto']} pago {dm(pe['pago_em'])})"
        elif pe: ev_ = f"NÃO ENTROU: pedido {pe['id']} {pe['produto']} R$ {pe['valor']} criado {dm(pe['criado_em'])} ficou '{pe['status']}' (o aviso CHECKOUT_PAID não chegou ou não achou o pedido)"
        elif 'Dominó Manauara' in desc: ev_ = 'NÃO ENTROU: checkout com nome do jogo, sem pedido no banco'
        else: ev_ = 'não é do jogo (checkout desconhecido)' + (' · tem referência externa' if ext else '')
    else:
        ev_ = ('não é do jogo (cobrança avulsa' + (', com referência externa: alug+' if ext else '') + ')') if 'Dominó Manauara' not in desc else 'NÃO ENTROU: cobrança com nome do jogo, sem checkout nem assinatura'
    k = 'nao' if 'NÃO ENTROU' in ev_ or 'NÃO LIGADA' in ev_ else 'entrou' if ev_.startswith('entrou') else 'fora'
    res[k] = res.get(k, 0) + 1
    linhas.append((k, f"{p.get('id')} | {p.get('billingType')} | R$ {p.get('value')} | {p.get('status')} | criada {str(p.get('dateCreated'))[:10]} venc {str(p.get('dueDate'))[:10]} paga {p.get('confirmedDate') or p.get('paymentDate')} | {'assinatura' if sid else 'checkout' if ck else 'avulsa'} | {ev_}"))
w('resumo:', json.dumps(res))
for k, t in linhas:
    if k == 'nao': w('  ✗', t)
for k, t in linhas:
    if k == 'entrou': w('  ✓', t)
w('  (fora do jogo:', res.get('fora', 0), 'cobranças; só a contagem)')
# no jogo: pedidos pagos em dezembro (o "este mês" do painel), para comparar
w('jogo: pedidos pagos desde 01/12 (Manaus):', json.dumps(q("SELECT COUNT(*) AS n, ROUND(SUM(valor), 2) AS soma FROM pedidos WHERE status = 'pago' AND pago_em >= 1796097600000 AND aparelho NOT LIKE 'teste-%'")))
w('jogo: pedidos abertos/expirados de dezembro (checkout iniciado e não pago):', json.dumps(q("SELECT status, COUNT(*) AS n FROM pedidos WHERE criado_em >= 1796097600000 AND status <> 'pago' GROUP BY status")))

# ---------------- (3) assinaturas com valor fora do prometido ----------------
w('\n== (3) assinaturas do jogo: valor no Asaas x prometido')
NORMAL = {'apm': 12.90, 'ap3': 27.90, 'ap12': 84.90}
nomes = {}
aps = sorted({a['aparelho'] for a in ass if a.get('aparelho')})
for i in range(0, len(aps), 40):
    ch = aps[i:i + 40]; lista = ','.join("'" + x.replace("'", "") + "'" for x in ch)
    for r in q(f"SELECT a.aparelho, COALESCE((SELECT nome FROM presenca WHERE aparelho = a.aparelho AND nome IS NOT NULL), (SELECT nome FROM jogadores_vistos WHERE aparelho = a.aparelho), (SELECT nome FROM ranking WHERE aparelho = a.aparelho ORDER BY atualizado DESC LIMIT 1)) AS nome FROM (SELECT DISTINCT aparelho FROM assinaturas WHERE aparelho IN ({lista})) a"):
        if 'aparelho' in r: nomes[r['aparelho']] = r['nome']
aud = {x['pedido']: x for x in q("SELECT pedido, em, alertas, asaas, valor_asaas, proxima, proxima_valor, esperado_prox, pagas FROM assinaturas_auditoria") if 'pedido' in x}
cont = {'conferidas': 0, 'divergentes': 0}
for a in sorted(ass, key=lambda x: x['criado_em']):
    if not a.get('assinatura') or a['status'] not in ('ativa', 'cancelada'): continue
    s = sub(a['assinatura'])
    if not isinstance(s, dict) or not s.get('id'): w('  ?', a['pedido'], 'assinatura não achada no Asaas'); continue
    if s.get('deleted') or s.get('status') != 'ACTIVE': continue
    cont['conferidas'] += 1
    stp, pj = get('/subscriptions/' + urllib.parse.quote(a['assinatura']) + '/payments?limit=50')
    l = pj.get('data') or [] if isinstance(pj, dict) else []
    pagas = sorted([x for x in l if x.get('status') in OKS], key=lambda x: str(x.get('dueDate')))
    pend = sorted([x for x in l if x.get('status') in ('PENDING', 'OVERDUE', 'AWAITING_RISK_ANALYSIS')], key=lambda x: str(x.get('dueDate')))
    normal = NORMAL.get(a['produto'], 0)
    esp = lambda i: float(a['valor']) if a['promo'] and i < a['promo'] and a['valor'] else normal
    probs = []
    for i, x in enumerate(pagas):
        if abs(float(x['value']) - esp(i)) > .005: probs.append(f"{i + 1}ª paga R$ {x['value']} (prometido {esp(i)})")
    for k, x in enumerate(pend):
        e = esp(len(pagas) + k)
        if abs(float(x['value']) - e) > .005: probs.append(f"a vencer {x['dueDate']} R$ {x['value']} (certo {e})")
    eP = esp(len(pagas) + len(pend))
    if abs(float(s.get('value') or 0) - eP) > .005 and (float(s.get('value') or 0) > eP or not a['promo'] or len(pagas) >= a['promo']): probs.append(f"valor da assinatura R$ {s.get('value')}, próxima {s.get('nextDueDate')} (certo {eP})")
    if not probs: continue
    cont['divergentes'] += 1
    u = aud.get(a['pedido']) or {}
    w(f"  ✗ {nomes.get(a['aparelho']) or 'sem apelido'} · {a['produto']} ({s.get('cycle')}) · assinou {dm(a['criado_em'])} a R$ {a['valor']} (promo {a['promo']}x) · pagas no Asaas {len(pagas)}, no banco {a['pagos']} · jogo: {a['status']}, reajustada {dm(a['reajustada']) if a['reajustada'] else 'não'}, tentativa {dm(a['reajuste_tentado']) if a['reajuste_tentado'] else 'nunca'}, erro: {a['reajuste_erro'] or '-'} · pedido {a['pedido']}")
    for pr in probs: w('      -', pr)
    if u: w('      última conferência diária:', dm(u.get('em')), u.get('alertas'))
w('resumo:', json.dumps(cont))
open(OUT, 'a').write('\n'.join(L) + '\n')
# rodada 1798898956
