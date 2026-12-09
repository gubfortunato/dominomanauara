# 09/12 (dono: "verificar os números do adm se estão corretos" e "cruzar dados de sócios que não renovaram"). Só SELECT no
# banco e só GET no Asaas; nada é alterado. Conta de novo, por outro caminho, o que a Área do dono mostra, e cruza os sócios
# com plano vencido. Sai criptografado. Uso: python3 adm_conferir.py <saída> <dias_por_produto.json>
import json, os, subprocess, sys, time, urllib.request, datetime, collections, unicodedata
OUT = sys.argv[1]; DIAS = json.load(open(sys.argv[2])); L = []
def w(*a): L.append(' '.join(str(x) for x in a))
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
j = lambda x: json.dumps(x, ensure_ascii=False)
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
A = int(time.time() * 1000); DIA = 86400000; MAN = 4 * 3600000
def ini(d): return int(datetime.datetime.strptime(d, '%Y-%m-%d').replace(tzinfo=datetime.timezone.utc).timestamp() * 1000) + MAN
def dia(t): return datetime.datetime.fromtimestamp((t - MAN) / 1000, datetime.timezone.utc).strftime('%Y-%m-%d')
def dm(t): return datetime.datetime.fromtimestamp((t - MAN) / 1000, datetime.timezone.utc).strftime('%d/%m %H:%M') if t else '-'
HOJE = dia(A); H0 = ini(HOJE); M0 = ini(HOJE[:8] + '01'); ONTEM0 = H0 - DIA
def fora(c='aparelho'): return f"{c} NOT LIKE 'teste-%' AND {c} NOT IN (SELECT aparelho FROM cortesias) AND {c} NOT IN (SELECT aparelho FROM dono_aparelhos)"
FORA = fora()
w('== conferência da Área do dono, agora', dm(A), '(Manaus)')

# [1] sócios agora, por categoria (cada plano valendo cai em uma só)
w('\n[1] planos valendo agora, por categoria:')
w(j(q(f"""SELECT
  SUM(aparelho LIKE 'teste-%') AS teste,
  SUM(aparelho NOT LIKE 'teste-%' AND aparelho IN (SELECT aparelho FROM dono_aparelhos)) AS do_dono,
  SUM(aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND aparelho IN (SELECT aparelho FROM cortesias)) AS cortesia,
  SUM({fora('p.aparelho')} AND EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago')) AS ja_pagou,
  SUM({fora('p.aparelho')} AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago')
      AND EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.tirado IS NULL)) AS presente_sem_pagar,
  SUM({fora('p.aparelho')} AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago')
      AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.tirado IS NULL)) AS sem_pagamento_nem_presente,
  COUNT(*) AS todos, COUNT(DISTINCT codigo) AS codigos
  FROM planos p WHERE ate > {A}""")))
w('   pagantes pela regra do painel (socios.js), para comparar com "ja_pagou":', j(q(f"""SELECT COUNT(DISTINCT p.codigo) AS pessoas, COUNT(*) AS aparelhos FROM planos p WHERE p.ate > {A}
  AND p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)
  AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.ate = p.ate AND g.tirado IS NULL
    AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago'))""")))
w('   planos valendo sem pagamento e sem presente (de onde vêm?):', j(q(f"""SELECT p.aparelho, p.ate, p.desde,
  (SELECT COUNT(*) FROM pedidos d WHERE d.aparelho = p.aparelho) AS pedidos, (SELECT GROUP_CONCAT(DISTINCT d.status) FROM pedidos d WHERE d.aparelho = p.aparelho) AS st,
  (SELECT COUNT(*) FROM presentes_dono g WHERE g.aparelho = p.aparelho) AS presentes_todos
  FROM planos p WHERE p.ate > {A} AND {fora('p.aparelho')} AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago')
  AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.tirado IS NULL) LIMIT 15""")))
w('   mesma pessoa (apelido igual) com 2+ aparelhos pagantes valendo:', j(q(f"""SELECT COUNT(*) AS apelidos, SUM(n) AS aparelhos FROM (SELECT lower(trim(n.nome)) AS k, COUNT(*) AS n
  FROM planos p JOIN jogadores_nome n ON n.aparelho = p.aparelho WHERE p.ate > {A} AND {fora('p.aparelho')}
  AND EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago') GROUP BY k HAVING n > 1)""")))

# [2] vendas
w('\n[2] pedidos por situação (todos):', j(q("SELECT status, COUNT(*) AS n, ROUND(SUM(valor), 2) AS soma FROM pedidos GROUP BY status")))
for nome, a0, a1 in [('hoje', H0, A), ('ontem', ONTEM0, H0), ('este mês', M0, A), ('últimos 7 dias', H0 - 6 * DIA, A)]:
    w(f'   pagos {nome} (pela hora do pagamento, Manaus): sem teste/dono/cortesia', j(q(f"SELECT COUNT(*) AS n, ROUND(SUM(valor), 2) AS soma FROM pedidos WHERE status = 'pago' AND pago_em >= {a0} AND pago_em < {a1} AND {FORA}")),
      '| todos', j(q(f"SELECT COUNT(*) AS n, ROUND(SUM(valor), 2) AS soma FROM pedidos WHERE status = 'pago' AND pago_em >= {a0} AND pago_em < {a1}")))
w('   este mês por produto:', j(q(f"SELECT produto, COUNT(*) AS n, ROUND(SUM(valor), 2) AS soma FROM pedidos WHERE status = 'pago' AND pago_em >= {M0} AND {FORA} GROUP BY produto ORDER BY soma DESC")))
w('   pagos sem pago_em (não entram em nenhum dia):', j(q("SELECT COUNT(*) AS n FROM pedidos WHERE status = 'pago' AND pago_em IS NULL")))
w('   já pagaram alguma vez (aparelhos):', j(q(f"SELECT COUNT(DISTINCT aparelho) AS n FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL AND aparelho <> '' AND {FORA}")))

# [3] jogadores
w('\n[3] jogadores (aparelhos):', j(q(f"""SELECT SUM(ultimo >= {H0}) AS abriram_hoje, SUM(ultimo >= {A - DIA}) AS abriram_24h, SUM(ultimo >= {A - 7 * DIA}) AS abriram_7d,
  SUM(ultimo >= {A - 30 * DIA}) AS abriram_30d, SUM(primeiro >= {H0}) AS novos_hoje, SUM(primeiro >= {H0 - 6 * DIA}) AS novos_7d, COUNT(*) AS todos FROM jogadores""")))
w('   pessoas por dia em acessos_hora (últimos 3 dias):', j(q(f"SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia >= '{dia(A - 2 * DIA)}' GROUP BY dia ORDER BY dia")))
w('   jogaram online 24h / 7d (jogadores_vistos):', j(q(f"SELECT SUM(visto_em > {A - DIA}) AS h24, SUM(visto_em > {A - 7 * DIA}) AS d7 FROM jogadores_vistos")))
w('   presença agora (1 min) / hoje:', j(q(f"SELECT SUM(visto_em > {A - 60000}) AS agora, SUM(visto_em >= {H0}) AS hoje, SUM(menor = 1 AND visto_em >= {H0}) AS menores_hoje FROM presenca")))
w('   NPS no banco:', j(q(f"SELECT COUNT(*) AS n, SUM(criado > {A - 30 * DIA}) AS d30, SUM(classe = 'promotor') AS prom, SUM(classe = 'detrator') AS detr FROM nps")))

# [4] sócios: o que pagaram x o tempo que têm, e quem não renovou
w('\n[4] sócios que já pagaram: tempo pago x plano, e quem não renovou')
ped = q(f"SELECT id, aparelho, produto, valor, pago_em FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL AND aparelho <> '' AND {FORA} ORDER BY pago_em")
SUB = f"(SELECT aparelho FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL AND {FORA})"
pl = {r['aparelho']: r for r in q(f"SELECT aparelho, ate, desde, codigo FROM planos WHERE aparelho IN {SUB}")}
tent = q(f"SELECT aparelho, produto, status, criado_em FROM pedidos WHERE status <> 'pago' AND aparelho IN {SUB} AND criado_em > {ini('2026-10-28')}")
ass = q(f"SELECT pedido, aparelho, produto, status, assinatura, pagos, criado_em, cancelada_em FROM assinaturas WHERE aparelho IN {SUB}")
jog = {r['aparelho']: r for r in q(f"SELECT aparelho, ultimo, partidas FROM jogadores WHERE aparelho IN {SUB}")}
vis = {r['aparelho']: r['visto_em'] for r in q(f"SELECT aparelho, visto_em FROM jogadores_vistos WHERE aparelho IN {SUB}")}
nom = {r['aparelho']: r['nome'] for r in q(f"SELECT aparelho, nome FROM jogadores_nome WHERE aparelho IN {SUB}")}
pres = collections.defaultdict(list)
for r in q(f"SELECT aparelho, tipo, ate_antes, ate, em, tirado FROM presentes_dono WHERE aparelho IN {SUB}"): pres[r['aparelho']].append(r)
lim = collections.Counter(r['aparelho'] for r in q(f"SELECT aparelho FROM limites WHERE aparelho IN {SUB} AND dia >= '{dia(A - 30 * DIA)}' AND (partidas > 0 OR mesas > 0)"))
if ped and 'erro' in ped[0]: w('   erro', j(ped)); ped = []
porAp = collections.defaultdict(list)
for p in ped: porAp[p['aparelho']].append(p)
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', (s or '').lower().strip()) if unicodedata.category(c) != 'Mn')
valendoPorNome = collections.defaultdict(set)
for ap, r in pl.items():
    if r['ate'] > A and nom.get(ap): valendoPorNome[norm(nom[ap])].add(ap)
GR = {'aps': 'passe 7 dias', 'apq': 'passe 15 dias', 'ap1': '1 mês avulso', 'apm': 'mensal (cartão, renova)', 'ap3': '3 meses (cartão, renova)', 'ap3u': '3 meses avulso',
      'ap12': '1 ano (cartão, renova)', 'ap12u': '1 ano avulso'}
gr = lambda p: GR.get(p, 'antigos (' + p + ')')
cons = collections.Counter(); consEx = []; vencidos = []; periodos = []
for ap, ps in porAp.items():
    fim = 0; desc = None
    for i, p in enumerate(ps):
        d = DIAS.get(p['produto']) or 0
        if not d or not p['pago_em']: desc = p['produto']; continue
        if fim and p['pago_em'] > fim: periodos.append((ps[i - 1]['produto'], fim, p['pago_em']))   # o período anterior acabou antes deste pagamento
        elif fim: periodos.append((ps[i - 1]['produto'], fim, -1))   # renovou antes de vencer
        fim = max(fim, p['pago_em']) + d * DIA
    if fim: periodos.append((ps[-1]['produto'], fim, None))
    r = pl.get(ap)
    if not r: cons['sem linha em planos'] += 1; continue
    temPres = any(g['tirado'] is None for g in pres.get(ap, []))
    if desc: cons['produto sem dias fixos (' + desc + ')'] += 1
    elif fim:
        dd = (r['ate'] - fim) / DIA
        k = 'igual (±1 dia)' if abs(dd) <= 1 else ('plano MAIOR que o pago' + (' (tem presente)' if temPres else '')) if dd > 1 else 'plano MENOR que o pago'
        cons[k] += 1
        if dd < -1 and len(consEx) < 25: consEx.append({'nome': nom.get(ap), 'pagou': [(x['produto'], x['valor'], dm(x['pago_em'])) for x in ps], 'esperado': dm(fim), 'plano': dm(r['ate']), 'dif_dias': round(dd, 1), 'presentes': len(pres.get(ap, []))})
    if r['ate'] <= A:
        ult = ps[-1]; n = norm(nom.get(ap))
        outros = [x for x in valendoPorNome.get(n, set()) if x != ap] if n else []
        tentou = [t for t in tent if t['aparelho'] == ap and t['criado_em'] >= r['ate'] - 3 * DIA]
        a_ = [a for a in ass if a['aparelho'] == ap]
        vencidos.append({'ap': ap, 'nome': nom.get(ap), 'produto': ult['produto'], 'grupo': gr(ult['produto']), 'pagou_vezes': len(ps), 'total': round(sum(x['valor'] for x in ps), 2),
          'venceu': r['ate'], 'dias': (A - r['ate']) / DIA, 'abriu_depois': (jog.get(ap) or {}).get('ultimo', 0) > r['ate'], 'ultimo_abriu': (jog.get(ap) or {}).get('ultimo', 0),
          'jogou_online_depois': (vis.get(ap) or 0) > r['ate'], 'bateu_limite_30d': lim.get(ap, 0), 'tentou_pagar': [(t['produto'], t['status'], dm(t['criado_em'])) for t in tentou],
          'outro_aparelho_valendo': len(outros), 'assinaturas': [(a['produto'], a['status'], a['pagos'], a['assinatura']) for a in a_]})
w('   pagaram (aparelhos):', len(porAp), '| com plano valendo:', sum(1 for ap in porAp if pl.get(ap) and pl[ap]['ate'] > A), '| vencido:', len(vencidos))
w('   tempo pago (somando os pedidos) x fim do plano:', j(dict(cons)))
for e in consEx: w('     MENOR:', j(e))
# quem não renovou
def faixa(d): return '0-3 dias' if d <= 3 else '4-7' if d <= 7 else '8-14' if d <= 14 else '15-30' if d <= 30 else 'mais de 30'
w('\n   vencidos por há quanto tempo venceu:', j(collections.Counter(faixa(v['dias']) for v in vencidos)))
w('   vencidos por último produto:', j(collections.Counter(v['grupo'] for v in vencidos).most_common()))
w('   vencidos que pagaram 1 vez / 2 ou mais:', sum(1 for v in vencidos if v['pagou_vezes'] == 1), '/', sum(1 for v in vencidos if v['pagou_vezes'] > 1))
w('   depois de vencer: continuam abrindo o app', sum(1 for v in vencidos if v['abriu_depois']), '| jogaram online', sum(1 for v in vencidos if v['jogou_online_depois']),
  '| abriram nos últimos 7 dias', sum(1 for v in vencidos if v['ultimo_abriu'] > A - 7 * DIA), '| bateram o limite grátis (30 dias)', sum(1 for v in vencidos if v['bateu_limite_30d']),
  '| tentaram pagar e não concluíram', sum(1 for v in vencidos if v['tentou_pagar']), '| têm outro aparelho com o mesmo apelido e plano valendo', sum(1 for v in vencidos if v['outro_aparelho_valendo']))
rec = [v for v in vencidos if v['produto'] in ('apm', 'ap3', 'ap12')]
w('   vencidos com plano que renova no cartão:', len(rec), j(collections.Counter(a[1] for v in rec for a in v['assinaturas'])))
# os períodos: renovou antes de vencer / até 7 dias depois / voltou depois / não voltou
res = collections.defaultdict(collections.Counter)
for prod, fim, prox in periodos:
    if fim > A: continue
    k = 'renovou antes de vencer' if prox == -1 else ('renovou até 7 dias depois' if prox is not None and prox <= fim + 7 * DIA else 'voltou depois de 7+ dias' if prox is not None else ('não renovou (venceu há 7+ dias)' if fim < A - 7 * DIA else 'não renovou ainda (venceu há menos de 7 dias)'))
    res[gr(prod)][k] += 1; res['TODOS'][k] += 1
w('\n   períodos pagos que já terminaram, o que aconteceu depois (por produto):')
for g, c in sorted(res.items(), key=lambda x: -sum(x[1].values())): w('    ', g, sum(c.values()), j(dict(c)))
# Asaas: os de cartão vencidos (só GET)
w('\n   Asaas, assinaturas no cartão de quem está vencido (só consulta):')
for v in rec[:30]:
    for a in v['assinaturas']:
        if not a[3]: continue
        st, s = get('/subscriptions/' + a[3]); st2, pg = get('/payments?subscription=' + a[3] + '&limit=3')
        ult = [(x.get('status'), x.get('dueDate'), x.get('value'), x.get('billingType')) for x in (pg.get('data') or [])[:3]]
        w('    ', v['nome'], v['produto'], 'venceu', dm(v['venceu']), '| no jogo:', a[1], '| Asaas:', s.get('status'), 'próxima', s.get('nextDueDate'), 'R$', s.get('value'), 'apagada' if s.get('deleted') else '', '| cobranças:', j(ult))
w('\n   lista dos vencidos nos últimos 30 dias (mais recentes primeiro):')
for v in sorted([v for v in vencidos if v['dias'] <= 30], key=lambda x: -x['venceu']):
    w('    ', v['nome'], '|', v['grupo'], '| venceu', dm(v['venceu']), f"({v['dias']:.0f}d)", '| pagou', v['pagou_vezes'], 'vez(es), R$', v['total'], '| último acesso', dm(v['ultimo_abriu']),
      '| online depois' if v['jogou_online_depois'] else '', '| limite' if v['bateu_limite_30d'] else '', '| tentou:' + j(v['tentou_pagar']) if v['tentou_pagar'] else '', '| outro aparelho valendo' if v['outro_aparelho_valendo'] else '',
      '| cartão:' + j([a[:3] for a in v['assinaturas']]) if v['assinaturas'] else '')
open(OUT, 'a').write('\n'.join(L) + '\n')
