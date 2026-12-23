# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
M = "date((%s - 14400000) / 1000, 'unixepoch')"
P = M % 'pago_em'
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
add('mes: vendas por dia (pago)', q(f"SELECT {P} d, COUNT(*) n, ROUND(SUM(valor),2) soma FROM pedidos WHERE status='pago' AND pago_em >= strftime('%s','2026-12-01 04:00:00')*1000 GROUP BY d ORDER BY d"))
add('mes total / tudo / devolvidos', q("SELECT (SELECT ROUND(SUM(valor),2) FROM pedidos WHERE status='pago' AND pago_em >= strftime('%s','2026-12-01 04:00:00')*1000) mes, (SELECT ROUND(SUM(valor),2) FROM pedidos WHERE status='pago') tudo, (SELECT COUNT(*) FROM pedidos WHERE status='pago') n, (SELECT COUNT(*) FROM pedidos WHERE status='devolvido') dev"))
add('hoje: vendas por hora e produto', q(f"SELECT strftime('%H:%M', (pago_em-14400000)/1000, 'unixepoch') h, produto, valor, status FROM pedidos WHERE status IN ('pago','devolvido') AND {P} = '2026-12-22' ORDER BY pago_em"))
add('valores de 24,90 nos ultimos 10 dias', q(f"SELECT {P} d, produto, valor, COUNT(*) n FROM pedidos WHERE status='pago' AND pago_em > {A}-10*86400000 GROUP BY d, produto, valor ORDER BY d DESC LIMIT 60"))
add('semana: vendas 15 a 21 e 8 a 14', q(f"SELECT CASE WHEN {P} BETWEEN '2026-12-15' AND '2026-12-21' THEN '15-21' WHEN {P} BETWEEN '2026-12-08' AND '2026-12-14' THEN '08-14' END s, COUNT(*) n, ROUND(SUM(valor),2) soma FROM pedidos WHERE status='pago' AND {P} BETWEEN '2026-12-08' AND '2026-12-21' GROUP BY s"))
NAT = "(SELECT aparelho FROM natal_presente)"
SOC = f"FROM planos p WHERE p.ate > {A} AND p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho=p.aparelho AND g.ate=p.ate AND g.tirado IS NULL AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho=g.aparelho AND d.status='pago'))"
add('socios agora: codigos e aparelhos', q(f"SELECT COUNT(DISTINCT codigo) codigos, COUNT(*) aparelhos {SOC}"))
add('planos valendo, tudo', q(f"SELECT COUNT(*) aparelhos, COUNT(DISTINCT codigo) codigos, SUM(aparelho IN (SELECT aparelho FROM cortesias)) cortesia, SUM(aparelho IN (SELECT aparelho FROM dono_aparelhos)) dono FROM planos WHERE ate > {A}"))
add('ja pagaram (aparelhos)', q(f"SELECT COUNT(DISTINCT aparelho) n FROM pedidos WHERE status='pago' AND {FORA}"))
add('jogadores', q("SELECT COUNT(*) abriram, SUM(jogou) jogaram, SUM(informou AND partidas>0) terminaram, MIN(primeiro) desde FROM jogadores"))
add('ativos 24h-ish hoje/7/30', q(f"SELECT SUM({M % 'ultimo'}='2026-12-22') hoje, SUM({M % 'ultimo'}>='2026-12-16') d7, SUM({M % 'ultimo'}>='2026-11-23') d30 FROM jogadores"))
add('pessoas por dia', q("SELECT dia, COUNT(DISTINCT aparelho) n FROM acessos_hora WHERE dia >= '2026-12-08' GROUP BY dia ORDER BY dia"))
add('terminaram uma partida', q("SELECT COUNT(DISTINCT CASE WHEN dia='2026-12-22' THEN aparelho END) hoje, COUNT(DISTINCT CASE WHEN dia>='2026-12-16' THEN aparelho END) d7, COUNT(DISTINCT aparelho) d30 FROM partidas_dia WHERE dia>='2026-11-23'"))
add('partidas por dia', q("SELECT dia, partidas FROM vivo_dia WHERE dia >= '2026-12-08' ORDER BY dia"))
add('pico', q("SELECT dia, hora, maximo FROM pico_hora WHERE dia >= '2026-11-23' ORDER BY maximo DESC LIMIT 4"))
add('codigos aleatorios / contagens grandes', q("SELECT (SELECT COUNT(*) FROM aparelhos) aparelhos, (SELECT COUNT(*) FROM jogadores_nome) nomes, (SELECT COUNT(*) FROM progresso) progresso, (SELECT COUNT(*) FROM presenca) presenca, (SELECT COUNT(*) FROM avisos) avisos"))
add('anuncios por espaco 7 dias', q("SELECT patro, espaco, SUM(vistas) vistas, SUM(cliques) cliques, COUNT(DISTINCT dia) dias FROM patro_contagem WHERE dia >= '2026-12-16' GROUP BY patro, espaco ORDER BY patro, vistas DESC LIMIT 40"))
for u in ('/precos', '/vivo/hoje', '/saude'): add('GET ' + u, [dict(zip(('st', 'r'), (lambda x: (x[0], x[1][:900]))(pega('https://api.gubfort.workers.dev' + u))))])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
