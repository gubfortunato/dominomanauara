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
MS = "SELECT id, aparelho, criado_em, nome, contato, marca, status FROM mensagens WHERE id IN (221, 224)"
z('msg', f"SELECT m.id, m.status, {H('m.criado_em')} em, substr(m.aparelho, 1, 6) ap, length(m.aparelho) tam, length(m.contato) contato, length(m.nome) nome, {H('j.primeiro')} primeiro, {H('j.ultimo')} ultimo, j.partidas, j.jogou, {H('p.desde')} desde, {H('p.ate')} ate FROM ({MS}) m LEFT JOIN jogadores j ON j.aparelho = m.aparelho LEFT JOIN planos p ON p.aparelho = m.aparelho")
PG = "SELECT DISTINCT o.aparelho FROM pedidos o WHERE o.status = 'pago' AND o.pago_em >= 1798300800000"
NM = "lower(replace(replace(replace(%s, ' ', ''), '.', ''), '_', ''))"
z('mesmo_apelido', f"SELECT m.id, substr(h.aparelho, 1, 6) ap, {H('MAX(h.em)')} em, {H('p.desde')} desde, {H('p.ate')} ate, {H('j.primeiro')} primeiro, {H('j.ultimo')} ultimo, j.partidas FROM ({MS}) m JOIN apelidos_hist eu ON eu.aparelho = m.aparelho JOIN apelidos_hist h ON {NM % 'h.nome'} = {NM % 'eu.nome'} AND h.aparelho <> m.aparelho LEFT JOIN planos p ON p.aparelho = h.aparelho LEFT JOIN jogadores j ON j.aparelho = h.aparelho GROUP BY m.id, h.aparelho")
z('nome_da_msg', f"SELECT m.id, substr(h.aparelho, 1, 6) ap, {H('p.ate')} ate FROM ({MS}) m JOIN apelidos_hist h ON {NM % 'h.nome'} = {NM % 'm.nome'} AND m.nome <> '' LEFT JOIN planos p ON p.aparelho = h.aparelho")
z('os_que_pagaram', f"SELECT substr(j.aparelho, 1, 6) ap, {H('j.primeiro')} primeiro, {H('j.ultimo')} ultimo, j.partidas, {H('p.ate')} ate FROM jogadores j JOIN planos p ON p.aparelho = j.aparelho WHERE substr(j.aparelho, 1, 6) IN ('9cee05','58daa9','e1d103','43a612','2ca8b4','841bcf','7a05ea','a7376b','29aca0')")
z('sexo', f"SELECT substr(s.aparelho, 1, 6) ap, s.sx FROM perfil_sexo s WHERE substr(s.aparelho, 1, 6) IN ('9cee05','58daa9','e1d103','43a612','2ca8b4','841bcf','7a05ea','a7376b','29aca0')")
z('acessos', f"SELECT substr(aparelho, 1, 6) ap, MIN(dia || ' ' || hora) de, MAX(dia || ' ' || hora) ate, COUNT(*) horas FROM acessos_hora WHERE substr(aparelho, 1, 6) IN ('9cee05','58daa9','e1d103','43a612','2ca8b4','841bcf') GROUP BY aparelho")
z('todas_msgs', "SELECT id, tipo, status, substr(aparelho, 1, 6) ap FROM mensagens WHERE id >= 215")

# rodada 1798543657.9859266
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
