# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request, urllib.error
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
M = "date((%s - 14400000) / 1000, 'unixepoch')"
P = M % 'pago_em'
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
def z(t,sql): add(t, q(sql)); time.sleep(4)
# 23/12 (pedido do dono): impulsionamento do Reels, 23 a 27/12. Só SELECT, só totais por dia
INI = 1797393600000   # 16/12/2026 0h em Manaus
D = "date((j.primeiro - 14400000) / 1000, 'unixepoch')"
JN = f"j.primeiro >= {INI} AND j.semente = 0 AND " + "j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT da.aparelho FROM dono_aparelhos da)"
JS = "EXISTS (SELECT 1 FROM planos pl WHERE pl.aparelho = j.aparelho AND pl.desde < j.primeiro - 600000)"   # sócio antigo que só trocou de aparelho
z('novos_sem_socio_antigo', f"SELECT {D} AS dia, SUM(NOT js) AS novos, SUM(js) AS socio_antigo_em_aparelho_novo, SUM(NOT js AND h < 75600000) AS ate21h, SUM(NOT js AND jogou > 0) AS jogaram_mao, SUM(NOT js AND partidas > 0) AS terminaram_partida FROM (SELECT j.primeiro AS primeiro, (j.primeiro - 14400000) % 86400000 AS h, j.jogou AS jogou, j.partidas AS partidas, {JS} AS js FROM jogadores j WHERE {JN}) j GROUP BY dia ORDER BY dia")
# 23/12 (dono: "não confunda novos com renovação sócio"): o aparelho é novo, mas a pessoa já era sócia? (mesma pessoa pagou antes em outro
# aparelho; a conta de sócio é mais antiga que o aparelho; ou o mesmo apelido já tinha pago). Só totais
ANTES = """(EXISTS (SELECT 1 FROM pagadores a JOIN pagadores b ON b.pessoa = a.pessoa AND b.pedido <> a.pedido JOIN pedidos o ON o.id = b.pedido WHERE a.pedido = p.id AND a.pessoa IS NOT NULL AND o.status = 'pago' AND o.pago_em < j.primeiro)
 OR EXISTS (SELECT 1 FROM planos pl WHERE pl.aparelho = j.aparelho AND pl.desde < j.primeiro - 600000))"""
z('vendas_de_novos', f"SELECT dia_da_chegada, ja_era_socio, COUNT(DISTINCT ap) AS aparelhos, SUM(ordem1) AS primeira_compra, COUNT(*) AS pagamentos, ROUND(SUM(valor), 2) AS valor, SUM(sem_id) AS sem_identificacao FROM (SELECT {D} AS dia_da_chegada, p.aparelho AS ap, p.valor AS valor, {ANTES} AS ja_era_socio, NOT EXISTS (SELECT 1 FROM pedidos x WHERE x.aparelho = p.aparelho AND x.status = 'pago' AND x.pago_em < p.pago_em) AS ordem1, NOT EXISTS (SELECT 1 FROM pagadores g WHERE g.pedido = p.id AND g.pessoa IS NOT NULL) AS sem_id FROM jogadores j JOIN pedidos p ON p.aparelho = j.aparelho WHERE {JN} AND p.status = 'pago' AND p.pago_em >= j.primeiro) GROUP BY dia_da_chegada, ja_era_socio ORDER BY dia_da_chegada")
z('todas_as_vendas_por_dia', f"SELECT date((p.pago_em - 14400000) / 1000, 'unixepoch') AS dia, COUNT(*) AS pagamentos, SUM(j.primeiro >= {INI}) AS em_aparelho_novo FROM pedidos p LEFT JOIN jogadores j ON j.aparelho = p.aparelho WHERE p.status = 'pago' AND p.pago_em >= {INI} GROUP BY dia ORDER BY dia")
z('presente_natal_em_novos', f"SELECT {D} AS dia, n.via AS via, COUNT(*) AS n FROM jogadores j JOIN natal_presente n ON n.aparelho = j.aparelho WHERE {JN} GROUP BY dia, via ORDER BY dia")
z('entradas', "SELECT dia, modo, n FROM funil_uso WHERE passo = 'entrada' AND dia >= '2026-12-16' ORDER BY dia, modo")
# 24/12 08h16 (3.64.12): janela 'Continue no navegador', pergunta do Instagram e convite do Natal; em aparelhos, so conta a partir daqui
z('contagem_janelas', "SELECT dia, passo, modo, n FROM funil_uso WHERE passo LIKE 'dentro-%' OR passo LIKE 'insta-%' OR passo LIKE 'natal-%' ORDER BY dia, passo, modo")
add('LEMBRETE', ['desde 24/12 11h33 (3.64.16) todo novo de 18+ ganha 7 dias de socio: as vendas de novos em 24 e 25/12 caem por isso, nao por causa do anuncio; dizer isso no relatorio', 'Usar SO ja_era_socio = 0 como venda de novo. Socio antigo que trocou de aparelho nao e novo nem venda nova. Renovacao nao conta. A base de 16 a 22/12 sai desta mesma consulta (nao usar os 366/9 escritos na tarefa). Impulsionamento: R$ 162 por 5 dias.'])
add('hora', [int((time.time() * 1000 - 14400000) / 1000 % 86400 / 60)])

z('fala_dia', "SELECT dia, SUM(n) n FROM reacao_uso WHERE dia >= '2026-12-19' GROUP BY dia ORDER BY dia")
z('fala_k', "SELECT dia, k, n FROM reacao_uso WHERE dia IN ('2026-12-27','2026-12-28') ORDER BY dia, n DESC")
z('online_dia', "SELECT dia, SUM(online) online, SUM(offline) offline, SUM(medidas) med FROM jogo_hora GROUP BY dia ORDER BY dia")
z('partidas', "SELECT dia, SUM(n) n, COUNT(*) ap FROM partidas_dia WHERE dia >= '2026-12-19' GROUP BY dia ORDER BY dia")
z('msgs', "SELECT tipo, strftime('%d/%m %H:%M', (criado_em - 14400000) / 1000, 'unixepoch') h, versao, texto FROM mensagens WHERE criado_em >= 1798332000000 ORDER BY criado_em")
z('campo', "SELECT dia, passo, modo, n FROM funil_uso WHERE passo LIKE 'papo-campo%' OR passo LIKE 'falas-%' ORDER BY dia, passo")

# rodada 1798543403.7247908
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
