# 01/12 (pedido do dono): sócio pagou (Pix, 30/11) e o app segue com o limite de 5 partidas; "aconteceu com outros também".
# Varre os pagamentos do Asaas desde 15/11: acha o pedido do jogo (pelo checkout), o plano do aparelho do pedido e os outros
# aparelhos com o mesmo apelido vistos depois do pagamento (com plano? batendo limite?). E o caso da mensagem: o cadastro pelo
# nome e pelo telefone (só por resumo sha256) e os aparelhos com o apelido (só por resumo). Só lê; não muda nada.
import json, subprocess, hashlib, unicodedata, re, time, sys, os, urllib.request
OUT = sys.argv[1]
NOME = '23962ede7dd097c79a57ee3f4ba4bfde31d5fa9514a3371b1ab832c31b8c8426'
FONE = '92ece0594beb95205fddd29f94fa899721ce7fe27ad26cc9acdd2f2ca9cf09cd'
APELIDO = '4ff85ccedfa19f11873bc7b47a7334b8fb6571019b2101a8ec8a84e08484b8f6'
A = int(time.time() * 1000); H = 3600000
HOJE = time.strftime('%Y-%m-%d', time.gmtime((A - 3 * H) / 1000))
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-200:]}]
def chave(n):
    s = unicodedata.normalize('NFD', str(n or '')).lower()
    return re.sub('[^a-z]', '', ''.join(c for c in s if not unicodedata.combining(c)))
sh = lambda t: hashlib.sha256(t.encode()).hexdigest()
h = lambda ap: sh(str(ap))[:8]
dt = lambda t: time.strftime('%d/%m %H:%M', time.gmtime((int(t or 0) - 4 * H) / 1000)) if t else '-'
K = os.environ.get('ASAAS_API_KEY', '')
AS = 'https://api-sandbox.asaas.com/v3' if '_hmlg_' in K else 'https://api.asaas.com/v3'
def asq(path):
    r = urllib.request.Request(AS + path, headers={'access_token': K, 'User-Agent': 'dominomanauara-servidor'})
    try:
        with urllib.request.urlopen(r, timeout=30) as x: return json.loads(x.read().decode())
    except Exception as e: return {'erro': str(e)[:100]}
L = []
NOMES = {}
for r in q("SELECT aparelho, nome FROM jogadores_nome") + q("SELECT aparelho, nome FROM presenca"):
    if r.get('aparelho') and r.get('nome'): NOMES.setdefault(r['aparelho'], set()).add(r['nome'])
# tudo de uma vez (cada consulta é uma chamada ao banco)
PL = {r['aparelho']: r for r in q("SELECT aparelho, ate, desde, codigo FROM planos")}
PR = {r['aparelho']: r for r in q("SELECT aparelho, visto_em, tela, modo FROM presenca")}
LI = {r['aparelho']: r for r in q(f"SELECT aparelho, mesas, partidas, publicas FROM limites WHERE dia = '{HOJE}'")}
OF = {r['aparelho']: r for r in q(f"SELECT aparelho, n FROM offline_uso WHERE dia = '{HOJE}'")}
BT = {}
for r in q("SELECT aparelho, tipo, em FROM limites_rede WHERE dia >= '2026-11-29' ORDER BY em"): BT.setdefault(r['aparelho'], []).append(r)
PED = q("SELECT id, checkout, aparelho, produto, valor, status, criado_em, pago_em FROM pedidos WHERE criado_em > 1762000000000")
ASS = {r['assinatura']: r['pedido'] for r in q("SELECT pedido, assinatura FROM assinaturas WHERE assinatura IS NOT NULL")}
def ativo(ap): p = PL.get(ap); return bool(p and int(p.get('ate') or 0) > A)
def info(ap):
    p = PL.get(ap); pr = PR.get(ap, {}); li = LI.get(ap, {}); off = OF.get(ap, {})
    li = {k: li[k] for k in ('mesas', 'partidas', 'publicas') if k in li}
    desde = (q(f"SELECT desde FROM aparelhos WHERE aparelho = '{ap}'") or [{}])[0].get('desde')
    pl = (('ATIVO até ' if ativo(ap) else 'VENCIDO em ') + dt(p['ate']) + ' | código ' + str(p['codigo'])) if p and p.get('ate') else ('conta sem plano | código ' + str(p['codigo']) if p else 'NENHUM')
    return f"{h(ap)} | apelidos {sorted(NOMES.get(ap, []))} | aparelho desde {dt(desde)} | plano: {pl} | visto {dt(pr.get('visto_em'))} {pr.get('tela') or ''}/{pr.get('modo') or ''} | hoje: online {li} offline {off.get('n')} | bateu limite: {[(b['tipo'], dt(b['em'])) for b in BT.get(ap, [])]}"
def irmaos(ap, depois):
    ks = {chave(n) for n in NOMES.get(ap, []) if chave(n)}
    return [a2 for a2, ns in NOMES.items() if a2 != ap and ({chave(n) for n in ns} & ks) and int(PR.get(a2, {}).get('visto_em') or 0) >= depois]
# 1) os pagamentos desde 15/11
pags = {}
for campo in ('paymentDate', 'dateCreated'):
    off = 0
    while off < 3000:
        j = asq(f'/payments?{campo}%5Bge%5D=2026-11-15&limit=100&offset={off}')
        for pm in j.get('data', []): pags[pm['id']] = pm
        if not j.get('hasMore'): break
        off += 100
pagos = [p for p in pags.values() if p.get('status') in ('RECEIVED', 'CONFIRMED', 'RECEIVED_IN_CASH')]
L.append(f'== pagamentos desde 15/11: {len(pags)} | pagos: {len(pagos)} | agora {dt(A)}')
cont = {}
for pm in sorted(pagos, key=lambda x: x.get('paymentDate') or x.get('dateCreated') or ''):
    chk = pm.get('checkoutSession') or ''
    ped = [x for x in PED if chk and x.get('checkout') == chk]
    if not ped and pm.get('subscription') in ASS: ped = [x for x in PED if x['id'] == ASS[pm.get('subscription')]]
    desc = str(pm.get('description') or '')
    if not ped and 'omin' not in desc: cont['de fora (alug+?)'] = cont.get('de fora (alug+?)', 0) + 1; continue
    c = asq(f"/customers/{pm.get('customer')}") if pm.get('customer') else {}
    ehcaso = sh(chave(c.get('name'))) == NOME or any(sh(re.sub(r'\D', '', str(c.get(k) or ''))[-11:]) == FONE for k in ('mobilePhone', 'phone'))
    L.append(f"-- {pm.get('value')} {pm.get('billingType')} {pm.get('status')} | pago {pm.get('paymentDate') or pm.get('clientPaymentDate')} | criado {pm.get('dateCreated')} | assinatura: {'sim' if pm.get('subscription') else 'não'}{' | <<< O CASO DA MENSAGEM' if ehcaso else ''}")
    if not ped:
        L.append(f"   pedido no jogo: NENHUM | descrição: {desc[:70]}"); cont['sem pedido'] = cont.get('sem pedido', 0) + 1; continue
    for x in ped:
        L.append(f"   pedido {x['produto']} {x['valor']} {x['status']} | criado {dt(x['criado_em'])} | pago {dt(x['pago_em'])}")
        if x['status'] != 'pago': cont['pedido não marcado pago'] = cont.get('pedido não marcado pago', 0) + 1
        if not x.get('aparelho'): L.append('   (pedido sem aparelho)'); continue
        L.append('   aparelho do pedido: ' + info(x['aparelho']))
        at = ativo(x['aparelho'])
        ir = irmaos(x['aparelho'], int(x['criado_em'] or 0))
        for a2 in ir: L.append('   MESMO APELIDO, visto depois: ' + info(a2))
        semplano_irmao = [a2 for a2 in ir if not ativo(a2)]
        k = 'plano ativo no aparelho do pedido' if at else 'plano NÃO ativo no aparelho do pedido'
        if at and semplano_irmao: k += ' + joga em outro aparelho sem plano'
        cont[k] = cont.get(k, 0) + 1
L.insert(1, '== resumo: ' + json.dumps(cont, ensure_ascii=False))
# 2) o caso da mensagem, pelo apelido
aps = [ap for ap, ns in NOMES.items() if any(sh(chave(n)) == APELIDO for n in ns)]
L.append(f'== aparelhos com o apelido da mensagem: {len(aps)}')
for ap in aps:
    L.append('   ' + info(ap))
    L.append(f"   pedidos: {[(x['produto'], x['valor'], x['status'], dt(x['criado_em']), dt(x['pago_em'])) for x in PED if x.get('aparelho') == ap]}")
    L.append(f"   mensagens: {[(dt(m['criado_em'])) for m in q(f'''SELECT criado_em FROM mensagens WHERE aparelho = '{ap}' ORDER BY criado_em''')]}")
open(OUT, 'a').write('\n'.join(L) + '\n')
