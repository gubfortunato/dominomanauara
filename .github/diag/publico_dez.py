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

# 29/12: dois aparelhos com o mesmo apelido ao mesmo tempo (pedido do dono). Só SELECT; sai criptografado
z('iguais agora', "WITH d AS (SELECT lower(trim(nome)) AS k FROM presenca WHERE visto_em > (strftime('%s','now')*1000 - 7200000) AND nome IS NOT NULL AND nome <> '' AND menor = 0 GROUP BY 1 HAVING COUNT(*) > 1), a AS (SELECT p.aparelho, p.nome, d.k, p.tela, p.modo, p.detalhe, p.visto_em, p.av FROM presenca p JOIN d ON lower(trim(p.nome)) = d.k WHERE p.visto_em > (strftime('%s','now')*1000 - 7200000))  SELECT a.k, substr(a.aparelho,1,6) ap, a.nome, a.av, a.tela, a.modo, strftime('%d/%m %H:%M', (a.visto_em - 14400000)/1000, 'unixepoch') visto, strftime('%d/%m %H:%M', (j.primeiro - 14400000)/1000, 'unixepoch') primeiro, strftime('%d/%m %H:%M', (j.ultimo - 14400000)/1000, 'unixepoch') ultimo, j.partidas, strftime('%d/%m %H:%M', (pl.desde - 14400000)/1000, 'unixepoch') plano_desde, strftime('%d/%m %H:%M', (pl.ate - 14400000)/1000, 'unixepoch') plano_ate, strftime('%d/%m %H:%M', (n.em - 14400000)/1000, 'unixepoch') presente FROM a LEFT JOIN jogadores j ON j.aparelho = a.aparelho LEFT JOIN planos pl ON pl.aparelho = a.aparelho LEFT JOIN natal_presente n ON n.aparelho = a.aparelho ORDER BY a.k, j.primeiro")
z('mesma rede hoje', "WITH d AS (SELECT lower(trim(nome)) AS k FROM presenca WHERE visto_em > (strftime('%s','now')*1000 - 7200000) AND nome IS NOT NULL AND nome <> '' AND menor = 0 GROUP BY 1 HAVING COUNT(*) > 1), a AS (SELECT p.aparelho, p.nome, d.k, p.tela, p.modo, p.detalhe, p.visto_em, p.av FROM presenca p JOIN d ON lower(trim(p.nome)) = d.k WHERE p.visto_em > (strftime('%s','now')*1000 - 7200000))  SELECT a.k, substr(pd.aparelho,1,6) ap, pd.dia, substr(pd.marca,1,6) rede, strftime('%d/%m %H:%M', (pd.em - 14400000)/1000, 'unixepoch') em FROM a JOIN pessoa_dia pd ON pd.aparelho = a.aparelho ORDER BY a.k, pd.em")
z('todos com o apelido', "WITH d AS (SELECT lower(trim(nome)) AS k FROM presenca WHERE visto_em > (strftime('%s','now')*1000 - 7200000) AND nome IS NOT NULL AND nome <> '' AND menor = 0 GROUP BY 1 HAVING COUNT(*) > 1), a AS (SELECT p.aparelho, p.nome, d.k, p.tela, p.modo, p.detalhe, p.visto_em, p.av FROM presenca p JOIN d ON lower(trim(p.nome)) = d.k WHERE p.visto_em > (strftime('%s','now')*1000 - 7200000))  SELECT d.k, substr(h.aparelho,1,6) ap, h.nome, strftime('%d/%m %H:%M', (h.em - 14400000)/1000, 'unixepoch') em, strftime('%d/%m %H:%M', (j.primeiro - 14400000)/1000, 'unixepoch') primeiro, strftime('%d/%m %H:%M', (j.ultimo - 14400000)/1000, 'unixepoch') ultimo, j.partidas, strftime('%d/%m %H:%M', (pl.ate - 14400000)/1000, 'unixepoch') plano_ate, substr(pl.codigo,1,2) cod2, (SELECT COUNT(*) FROM planos q WHERE q.codigo = pl.codigo) aps_no_codigo FROM d JOIN apelidos_hist h ON lower(trim(h.nome)) = d.k LEFT JOIN jogadores j ON j.aparelho = h.aparelho LEFT JOIN planos pl ON pl.aparelho = h.aparelho ORDER BY d.k, j.primeiro LIMIT 80")
z('pedidos deles', "WITH d AS (SELECT lower(trim(nome)) AS k FROM presenca WHERE visto_em > (strftime('%s','now')*1000 - 7200000) AND nome IS NOT NULL AND nome <> '' AND menor = 0 GROUP BY 1 HAVING COUNT(*) > 1), a AS (SELECT p.aparelho, p.nome, d.k, p.tela, p.modo, p.detalhe, p.visto_em, p.av FROM presenca p JOIN d ON lower(trim(p.nome)) = d.k WHERE p.visto_em > (strftime('%s','now')*1000 - 7200000))  SELECT a.k, substr(a.aparelho,1,6) ap, pe.plano, pe.status, strftime('%d/%m %H:%M', (pe.criado_em - 14400000)/1000, 'unixepoch') criado, strftime('%d/%m %H:%M', (pe.pago_em - 14400000)/1000, 'unixepoch') pago FROM a JOIN pedidos pe ON pe.aparelho = a.aparelho ORDER BY a.k, pe.criado_em DESC LIMIT 40")
z('pedidos colunas', "SELECT name FROM pragma_table_info('pedidos')")
z('repetidos 7 dias', "WITH v AS (SELECT lower(trim(nome)) k, COUNT(*) n FROM jogadores_vistos WHERE visto_em > (strftime('%s','now')*1000 - 604800000) AND nome IS NOT NULL AND nome <> '' GROUP BY 1) SELECT COUNT(*) nomes, SUM(n) aparelhos, SUM(n > 1) nomes_repetidos, SUM(CASE WHEN n > 1 THEN n ELSE 0 END) aparelhos_repetidos, MAX(n) maior FROM v")
add('hora', [int((time.time() * 1000 - 14400000) / 1000 % 86400 / 60)])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
# rodada 1798558740
