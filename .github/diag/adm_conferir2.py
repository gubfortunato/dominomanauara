# 09/12 (dono: "cruzar dados de sócios que não renovaram"), 2ª parte. Só SELECT; nada é alterado. Sai criptografado.
# Quem venceu sem renovar recebeu os avisos de fim de plano? E o número certo de "pessoas em 24 h" (acessos por hora).
import json, subprocess, sys, time, datetime
OUT = sys.argv[1]; L = []
def w(*a): L.append(' '.join(str(x) for x in a))
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
j = lambda x: json.dumps(x, ensure_ascii=False)
A = int(time.time() * 1000); DIA = 86400000; MAN = 4 * 3600000
quando = lambda t: datetime.datetime.fromtimestamp((t - MAN) / 1000, datetime.timezone.utc)
hoje, ontem, hora = quando(A).strftime('%Y-%m-%d'), quando(A - DIA).strftime('%Y-%m-%d'), quando(A).hour
FORA = "p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
w('\n== 2ª parte, agora', quando(A).strftime('%d/%m %H:%M'))
w('[A] pessoas em 24 h: pela presença (como o painel mostra hoje)', j(q(f"SELECT COUNT(*) AS n, SUM(menor) AS menores FROM presenca WHERE visto_em > {A - DIA} AND aparelho NOT LIKE 'teste-publicacao-%'")),
  '| pelos acessos por hora (24 faixas de hora)', j(q(f"""SELECT COUNT(DISTINCT a.aparelho) AS n, COUNT(DISTINCT CASE WHEN n.menor = 1 THEN a.aparelho END) AS menores FROM acessos_hora a
    LEFT JOIN jogadores_nome n ON n.aparelho = a.aparelho WHERE (a.dia = '{hoje}' OR (a.dia = '{ontem}' AND a.hora > {hora})) AND a.aparelho NOT LIKE 'teste-%'""")),
  '| presença com visto_em = 0 (saíram do app)', j(q("SELECT COUNT(*) AS n FROM presenca WHERE visto_em = 0")))
V = f"""FROM planos p WHERE p.ate <= {A} AND p.ate > {A - 30 * DIA} AND {FORA} AND EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago')"""
w('[B] venceram nos últimos 30 dias sem renovar:', j(q(f"""SELECT COUNT(*) AS n,
  SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho)) AS com_notificacao,
  SUM(EXISTS (SELECT 1 FROM lembretes_plano l WHERE l.aparelho = p.aparelho AND l.ate = p.ate)) AS aviso_acabando,
  SUM(EXISTS (SELECT 1 FROM lembretes_plano_fim l WHERE l.aparelho = p.aparelho AND l.ate = p.ate)) AS aviso_acabou,
  SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho) AND NOT EXISTS (SELECT 1 FROM lembretes_plano_fim l WHERE l.aparelho = p.aparelho AND l.ate = p.ate) AND p.ate < {A - DIA}) AS com_notificacao_sem_aviso_fim
  {V}""")))
w('   por dia do vencimento: [dia, venceram, com notificação, aviso acabando, aviso acabou]:', j(q(f"""SELECT date((p.ate - {MAN}) / 1000, 'unixepoch') AS dia, COUNT(*) AS n,
  SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho)) AS notif,
  SUM(EXISTS (SELECT 1 FROM lembretes_plano l WHERE l.aparelho = p.aparelho AND l.ate = p.ate)) AS acabando,
  SUM(EXISTS (SELECT 1 FROM lembretes_plano_fim l WHERE l.aparelho = p.aparelho AND l.ate = p.ate)) AS acabou {V} GROUP BY dia ORDER BY dia""")))
w('   sócios com plano valendo e notificação ligada:', j(q(f"SELECT COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho)) AS notif FROM planos p WHERE p.ate > {A} AND {FORA}")))
w('   avisos de fim de plano mandados por dia (7 dias):', j(q(f"SELECT date((enviado_em - {MAN}) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM lembretes_plano WHERE enviado_em > {A - 7 * DIA} GROUP BY dia ORDER BY dia")),
  '| acabou:', j(q(f"SELECT date((enviado_em - {MAN}) / 1000, 'unixepoch') AS dia, COUNT(*) AS n FROM lembretes_plano_fim WHERE enviado_em > {A - 7 * DIA} GROUP BY dia ORDER BY dia")))
w('   vão vencer nos próximos 7 dias (sem cartão que renova):', j(q(f"""SELECT date((p.ate - {MAN}) / 1000, 'unixepoch') AS dia, COUNT(*) AS n, SUM(EXISTS (SELECT 1 FROM avisos_id i WHERE i.aparelho = p.aparelho)) AS notif
  FROM planos p WHERE p.ate > {A} AND p.ate <= {A + 7 * DIA} AND {FORA} AND NOT EXISTS (SELECT 1 FROM assinaturas s WHERE s.aparelho = p.aparelho AND s.status = 'ativa') GROUP BY dia ORDER BY dia""")))
open(OUT, 'a').write('\n'.join(L) + '\n')
