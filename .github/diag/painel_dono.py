# 08/12 (dono, só diagnóstico; só SELECT): os números da Área do dono que não batem entre si. Sai criptografado.
import json, subprocess, sys, time, datetime
OUT = sys.argv[1]; L = []
def w(*a): L.append(' '.join(str(x) for x in a))
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
j = lambda x: json.dumps(x, ensure_ascii=False)
A = int(time.time() * 1000); DIA = 86400000; MAN = 4 * 3600000
ini = lambda d: int(datetime.datetime.strptime(d, '%Y-%m-%d').replace(tzinfo=datetime.timezone.utc).timestamp() * 1000) + MAN   # 00h de Manaus
dm = lambda t: datetime.datetime.fromtimestamp((t - MAN) / 1000, datetime.timezone.utc).strftime('%d/%m %H:%M') if t else '-'
OK = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM cortesias) AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
w('== painel do dono, agora', dm(A))
# 1. "já foram sócias"
w('\n[1] já pagaram alguma vez (aparelhos distintos com pedido pago; sem teste, cortesia e dono):', j(q(f"SELECT COUNT(DISTINCT aparelho) AS n FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL AND {OK}")),
  '| com teste/cortesia/dono:', j(q("SELECT COUNT(DISTINCT aparelho) AS n FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL")))
# 2. pessoas por dia (acessos_hora) para as duas médias
w('\n[2] pessoas diferentes por dia (acessos_hora, todos os aparelhos que mandaram presença):')
w(j(q("SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia >= '2026-11-23' GROUP BY dia ORDER BY dia")))
w('   aparelhos do dono em acessos_hora por dia:', j(q("SELECT dia, COUNT(DISTINCT aparelho) AS n FROM acessos_hora WHERE dia >= '2026-11-29' AND aparelho IN (SELECT aparelho FROM dono_aparelhos) GROUP BY dia")))
# 3. jogadores: aparelhos que abriram x que jogaram
c30 = ini((datetime.datetime.utcfromtimestamp((A - MAN) / 1000) - datetime.timedelta(days=29)).strftime('%Y-%m-%d'))
w('\n[3] jogadores (por aparelho):', j(q(f"""SELECT COUNT(*) AS abriram_total, SUM(jogou) AS jogaram_total, SUM(semente = 1) AS semente, MIN(primeiro) AS primeiro,
  SUM(ultimo >= {c30}) AS abriram_30d, SUM(jogou = 1 AND ultimo >= {c30}) AS jogaram_e_abriram_30d, SUM(jogou = 0 AND ultimo >= {c30}) AS so_abriram_30d,
  SUM(primeiro >= {c30}) AS novos_30d FROM jogadores""")))
# 4. vendas por dia (como no Crescimento: sem teste, cortesia e dono)
w('\n[4] vendas por dia (Manaus), como no Crescimento:')
w(j(q(f"SELECT date((pago_em - {MAN}) / 1000, 'unixepoch') AS dia, COUNT(*) AS n, ROUND(SUM(valor), 2) AS soma FROM pedidos WHERE status = 'pago' AND pago_em >= {ini('2026-11-23')} AND aparelho IS NOT NULL AND {OK} GROUP BY dia ORDER BY dia")))
w('   e sem filtro (como o "este mês" de Pagamentos):', j(q(f"SELECT COUNT(*) AS n, ROUND(SUM(valor), 2) AS soma FROM pedidos WHERE status = 'pago' AND pago_em >= {ini('2026-12-01')}")))
# 5. turma de 30/11
s0, s1 = ini('2026-11-30'), ini('2026-12-07')
w('\n[5] novos da semana de 30/11 (semente = 0):', j(q(f"""SELECT COUNT(*) AS todos, SUM(j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT aparelho FROM cortesias) AND j.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)) AS no_painel,
  SUM(primeiro <= {A - 7 * DIA}) AS ja_tem_7_dias, SUM(primeiro <= {A - 7 * DIA} AND ultimo - primeiro >= {7 * DIA}) AS ficaram,
  SUM(primeiro <= {ini('2026-12-07') + 12 * 3600000 - 7 * DIA}) AS tinham_7_dias_em_0712_12h
  FROM jogadores j WHERE semente = 0 AND primeiro >= {s0} AND primeiro < {s1}""")))
w('   chegada por dia nessa semana:', j(q(f"SELECT date((primeiro - {MAN}) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM jogadores WHERE semente = 0 AND primeiro >= {s0} AND primeiro < {s1} GROUP BY dia ORDER BY dia")))
w('   da semana, aparelhos que hoje estão em cortesias/dono (saem do painel):', j(q(f"SELECT COUNT(*) AS n FROM jogadores WHERE semente = 0 AND primeiro >= {s0} AND primeiro < {s1} AND (aparelho IN (SELECT aparelho FROM cortesias) OR aparelho IN (SELECT aparelho FROM dono_aparelhos))")))
# 7. convites
w('\n[7] convites (chegaram pelo link de uma mesa), últimos 30 dias:')
conv = q(f"""SELECT c.aparelho, c.em, c.quarta,
  (SELECT visto_em FROM jogadores_vistos v WHERE v.aparelho = c.aparelho) AS v1, (SELECT visto_em FROM presenca p WHERE p.aparelho = c.aparelho) AS v2,
  (SELECT MAX(atualizado) FROM ranking r WHERE r.aparelho = c.aparelho) AS v3, (SELECT ultimo FROM jogadores g WHERE g.aparelho = c.aparelho) AS v4,
  (SELECT 1 FROM planos x WHERE x.aparelho = c.aparelho AND x.ate > 0 AND x.desde >= c.em) AS socio,
  (SELECT 1 FROM pedidos d WHERE d.aparelho = c.aparelho AND d.status = 'pago' AND d.pago_em >= c.em) AS pagou,
  (SELECT 1 FROM presentes_dono g WHERE g.aparelho = c.aparelho) AS presente, (SELECT 1 FROM planos x WHERE x.aparelho = c.aparelho AND x.ate > {A}) AS valendo
  FROM convites c WHERE c.em > {A - 30 * DIA} ORDER BY c.em""")
if conv and 'erro' not in conv[0]:
    amanha = lambda t: ini(datetime.datetime.utcfromtimestamp((t - MAN) / 1000).strftime('%Y-%m-%d')) + DIA
    volt = lambda c: max(int(c['v1'] or 0), int(c['v2'] or 0), int(c['v3'] or 0)) >= amanha(c['em'])
    volt4 = lambda c: max(int(c['v1'] or 0), int(c['v2'] or 0), int(c['v3'] or 0), int(c['v4'] or 0)) >= amanha(c['em'])
    w('   total', len(conv), '| voltaram (como o painel: jogadores_vistos 30 dias, presença 1 dia, ranking)', sum(1 for c in conv if volt(c)), '| voltaram contando também jogadores.ultimo', sum(1 for c in conv if volt4(c)))
    w('   viraram sócio (painel: plano criado depois do convite OU pagou depois):', sum(1 for c in conv if c['socio'] or c['pagou']), '| só pagou:', sum(1 for c in conv if c['pagou']), '| plano sem pagar (presente/cortesia):', sum(1 for c in conv if c['socio'] and not c['pagou']), '| com plano valendo agora:', sum(1 for c in conv if c['valendo']))
    w('   primeiro convite registrado:', dm(conv[0]['em']))
    por = {}
    for c in conv:
        d = datetime.datetime.utcfromtimestamp((c['em'] - MAN) / 1000).strftime('%Y-%m-%d'); x = por.setdefault(d, [0, 0, 0, 0]); x[0] += 1; x[1] += 1 if volt(c) else 0; x[2] += 1 if (c['socio'] or c['pagou']) else 0; x[3] += 1 if c['quarta'] else 0
    w('   por dia [novos, voltaram, sócio, na Quarta]:', j(por))
else: w('   erro', str(conv)[:300])
w('   tabela convites inteira:', j(q("SELECT COUNT(*) AS n, MIN(em) AS min FROM convites")))
w('   jogadores_vistos guarda até:', j(q("SELECT COUNT(*) AS n, MIN(visto_em) AS mais_antigo FROM jogadores_vistos")))
# 6. auditoria das assinaturas: alertas de agora
w('\n[6] assinaturas: alertas da última conferência')
for r in q("""SELECT u.pedido, u.em, u.alertas, a.status, a.produto, (SELECT nome FROM jogadores_nome n WHERE n.aparelho = a.aparelho) AS nome FROM assinaturas_auditoria u JOIN assinaturas a ON a.pedido = u.pedido
  WHERE u.alertas <> '[]' AND a.aparelho NOT LIKE 'teste-%' ORDER BY u.em"""):
    if 'pedido' not in r: w('  ', r); continue
    try: ks = [x.get('k') for x in json.loads(r['alertas'])]
    except Exception: ks = r['alertas']
    w('  ', dm(r['em']), r['nome'], r['produto'], r['status'], ks)
w('   ativas/aud:', j(q("SELECT (SELECT COUNT(*) FROM assinaturas WHERE status = 'ativa' AND aparelho NOT LIKE 'teste-%') AS ativas, (SELECT COUNT(*) FROM assinaturas WHERE status = 'ativa' AND promo > 0 AND pagos >= promo AND reajustada IS NULL AND aparelho NOT LIKE 'teste-publicacao-%') AS passaram_promo")))
open(OUT, 'a').write('\n'.join(L) + '\n')
