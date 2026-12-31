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

W = """WITH novo AS (SELECT DISTINCT m.aparelho a, lower(trim(m.nome)) n FROM mensagens m WHERE m.criado_em BETWEEN 1798646400000 AND 1798669800000 AND m.aparelho IS NOT NULL AND m.nome IS NOT NULL AND m.contato <> '' AND NOT EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = m.aparelho)),
 outro AS (SELECT DISTINCT p.aparelho a, novo.n n FROM planos p JOIN novo ON 1 = 1 WHERE p.ate > 1798560000000 AND (EXISTS (SELECT 1 FROM jogadores_nome j WHERE j.aparelho = p.aparelho AND lower(trim(j.nome)) = novo.n) OR EXISTS (SELECT 1 FROM jogadores_vistos v WHERE v.aparelho = p.aparelho AND lower(trim(v.nome)) = novo.n))),
 par AS (SELECT a, n, 'novo' q FROM novo WHERE n IN (SELECT n FROM outro) UNION SELECT a, n, 'socio' q FROM outro) """
T = "datetime(%s/1000-14400,'unixepoch')"
z('pares', W + "SELECT substr(par.a,1,6) a, q, n, " + T % 'j.primeiro' + " primeiro, " + T % 'j.ultimo' + " ultimo, j.partidas, j.maos, jn.av, jn.nome FROM par LEFT JOIN jogadores j ON j.aparelho = par.a LEFT JOIN jogadores_nome jn ON jn.aparelho = par.a ORDER BY n, q")
z('mensagens', W + "SELECT substr(m.aparelho,1,6) a, " + T % 'm.criado_em' + " d, m.tipo, m.versao, substr(m.texto,1,300) t FROM mensagens m JOIN par ON par.a = m.aparelho ORDER BY m.criado_em")
z('conversa', W + "SELECT substr(s.aparelho,1,6) a, " + T % 's.em' + " d, s.de, substr(s.texto,1,300) t FROM suporte s JOIN par ON par.a = s.aparelho ORDER BY s.em")
z('acessos', W + "SELECT substr(h.aparelho,1,6) a, h.dia, group_concat(h.hora) hs FROM acessos_hora h JOIN par ON par.a = h.aparelho WHERE h.dia >= '2026-12-26' GROUP BY h.aparelho, h.dia ORDER BY h.dia, a")
z('presenca', W + "SELECT substr(p.aparelho,1,6) a, " + T % 'p.visto_em' + " visto, p.av, p.nv, p.tela, p.modo FROM presenca p JOIN par ON par.a = p.aparelho")
z('rede do dia', W + "SELECT l.dia, substr(l.marca,1,6) marca, l.tipo, substr(l.aparelho,1,6) a, " + T % 'l.em' + " d FROM limites_rede l JOIN par ON par.a = l.aparelho ORDER BY l.em DESC LIMIT 30")
z('pessoa dia', W + "SELECT d.dia, substr(d.marca,1,6) marca, substr(d.aparelho,1,6) a, " + T % 'd.em' + " d FROM pessoa_dia d JOIN par ON par.a = d.aparelho ORDER BY d.em DESC LIMIT 20")
z('pedidos', W + "SELECT substr(p.aparelho,1,6) a, p.produto, p.valor, p.status, " + T % 'p.criado_em' + " criado, " + T % 'p.pago_em' + " pago, substr(p.marca,1,6) marca FROM pedidos p JOIN par ON par.a = p.aparelho ORDER BY p.criado_em")
z('planos', W + "SELECT substr(p.aparelho,1,6) a, " + T % 'p.desde' + " desde, " + T % 'p.ate' + " ate FROM planos p JOIN par ON par.a = p.aparelho")
z('presentes', W + "SELECT substr(p.aparelho,1,6) a, p.tipo, p.dias, " + T % 'p.ate' + " ate, " + T % 'p.em' + " em FROM presentes p JOIN par ON par.a = p.aparelho")
z('natal', W + "SELECT substr(p.aparelho,1,6) a, p.via, " + T % 'p.ate' + " ate, " + T % 'p.em' + " em FROM natal_presente p JOIN par ON par.a = p.aparelho")
z('vistos', W + "SELECT substr(p.aparelho,1,6) a, p.nome, p.av, " + T % 'p.visto_em' + " d FROM jogadores_vistos p JOIN par ON par.a = p.aparelho")
z('partidas', W + "SELECT substr(p.aparelho,1,6) a, group_concat(p.dia || '=' || p.n, ' ') x FROM partidas_dia p JOIN par ON par.a = p.aparelho WHERE p.dia >= '2026-12-20' GROUP BY p.aparelho")
z('avisos', W + "SELECT substr(v.aparelho,1,6) a, substr(v.endpoint,1,40) e FROM avisos_id v JOIN par ON par.a = v.aparelho")
z('homonimos', W + "SELECT COUNT(DISTINCT j.aparelho) n FROM jogadores_nome j WHERE lower(trim(j.nome)) IN (SELECT n FROM par)")
z('cols', "SELECT sql FROM sqlite_master WHERE name IN ('mensagens')")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
