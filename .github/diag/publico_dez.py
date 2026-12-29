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

def H(c): return "strftime('%%d/%%m %%H:%%M', (%s - 14400000) / 1000, 'unixepoch')" % c
MS = "SELECT id, aparelho, criado_em FROM mensagens WHERE tipo = 'problema' AND aparelho <> '' AND criado_em >= 1798383600000 AND versao = '3.64.54'"
z('msg', f"SELECT m.id, {H('m.criado_em')} em, substr(m.aparelho, 1, 6) ap, length(m.aparelho) tam, length(m.contato) contato, length(m.nome) nome, {H('j.primeiro')} primeiro, {H('j.ultimo')} ultimo, j.partidas, j.jogou, {H('p.desde')} desde, {H('p.ate')} ate, p.ate - m.criado_em AS sobra, n.via, {H('n.em')} natal_em, {H('n.ate')} natal_ate FROM ({MS}) m LEFT JOIN jogadores j ON j.aparelho = m.aparelho LEFT JOIN planos p ON p.aparelho = m.aparelho LEFT JOIN natal_presente n ON n.aparelho = m.aparelho")
z('pedidos_deles', f"SELECT m.id, substr(o.aparelho, 1, 6) ap, o.produto, o.valor, o.status, {H('o.criado_em')} criado, {H('o.pago_em')} pago FROM ({MS}) m JOIN pedidos o ON o.aparelho = m.aparelho ORDER BY m.id, o.criado_em")
z('trimestrais_pagos', f"SELECT substr(o.aparelho, 1, 6) ap, o.produto, o.valor, o.status, {H('o.criado_em')} criado, {H('o.pago_em')} pago, {H('p.desde')} desde, {H('p.ate')} ate, {H('j.primeiro')} primeiro, {H('j.ultimo')} ultimo, j.partidas, pg.pessoa IS NOT NULL AS com_pessoa FROM pedidos o LEFT JOIN planos p ON p.aparelho = o.aparelho LEFT JOIN jogadores j ON j.aparelho = o.aparelho LEFT JOIN pagadores pg ON pg.pedido = o.id WHERE o.status = 'pago' AND o.pago_em >= 1798300800000 AND o.valor BETWEEN 27 AND 28.5 ORDER BY o.pago_em")
z('pagos_sem_plano', f"SELECT substr(o.aparelho, 1, 6) ap, o.produto, o.valor, {H('o.pago_em')} pago, {H('p.ate')} ate FROM pedidos o LEFT JOIN planos p ON p.aparelho = o.aparelho WHERE o.status = 'pago' AND o.pago_em >= 1797393600000 AND (p.ate IS NULL OR p.ate < {A}) ORDER BY o.pago_em")
z('unidos', f"SELECT substr(de, 1, 6) de, substr(para, 1, 6) para, {H('em')} em FROM codigos_unidos WHERE em >= 1798300800000 ORDER BY em")
z('vinculos', f"SELECT m.id, substr(v.a, 1, 6) a, substr(v.b, 1, 6) b, {H('v.em')} em FROM ({MS}) m JOIN vinculos v ON v.a = m.aparelho OR v.b = m.aparelho")
z('mesma_marca', f"SELECT x.id, substr(o.aparelho, 1, 6) ap, o.produto, o.valor, o.status, {H('o.criado_em')} criado, {H('o.pago_em')} pago FROM (SELECT id, marca FROM mensagens WHERE tipo = 'problema' AND aparelho <> '' AND criado_em >= 1798383600000 AND versao = '3.64.54') x JOIN pedidos o ON o.marca = x.marca AND o.criado_em >= 1798300800000")
z('pendentes', f"SELECT o.status, o.produto, COUNT(*) n FROM pedidos o WHERE o.criado_em >= 1798344000000 GROUP BY o.status, o.produto")

# rodada 1798543546.634763
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
