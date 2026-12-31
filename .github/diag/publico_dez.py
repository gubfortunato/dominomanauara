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

W = """WITH novo AS (SELECT DISTINCT s.aparelho a, lower(trim(m.nome)) n FROM mensagens m JOIN suporte s ON s.msg = m.id WHERE m.criado_em BETWEEN 1798646400000 AND 1798677000000 AND m.nome IS NOT NULL AND length(trim(m.nome)) > 2),
 outro AS (SELECT DISTINCT p.aparelho a, novo.n n FROM planos p JOIN novo ON 1 = 1 WHERE p.ate > 1798560000000 AND p.aparelho <> novo.a AND EXISTS (SELECT 1 FROM jogadores_nome j WHERE j.aparelho = p.aparelho AND lower(trim(j.nome)) = novo.n)),
 par AS (SELECT a, n, 'novo' q FROM novo WHERE n IN (SELECT n FROM outro) UNION SELECT a, n, 'socio' q FROM outro) """
T = "datetime(%s/1000-14400,'unixepoch')"
z('pares', W + "SELECT substr(par.a,1,6) a, q, " + T % 'j.primeiro' + " primeiro, " + T % 'j.ultimo' + " ultimo, j.partidas, j.maos, jn.av, jn.nome FROM par LEFT JOIN jogadores j ON j.aparelho = par.a LEFT JOIN jogadores_nome jn ON jn.aparelho = par.a ORDER BY n, q")
z('conversa', W + "SELECT substr(s.aparelho,1,6) a, " + T % 's.em' + " d, s.de, substr(s.texto,1,500) t, m.aparelho ap, m.versao v, substr(m.marca,1,8) marca FROM suporte s JOIN par ON par.a = s.aparelho LEFT JOIN mensagens m ON m.id = s.msg ORDER BY s.em")
z('acessos', W + "SELECT substr(h.aparelho,1,6) a, h.dia, group_concat(h.hora) hs FROM acessos_hora h JOIN par ON par.a = h.aparelho WHERE h.dia >= '2026-12-28' GROUP BY h.aparelho, h.dia ORDER BY h.dia, a")
z('presenca', W + "SELECT substr(p.aparelho,1,6) a, " + T % 'p.visto_em' + " visto, p.nome, p.av, p.nv, p.tela, p.modo FROM presenca p JOIN par ON par.a = p.aparelho")
z('redes iguais', W + "SELECT d.dia, substr(d.marca,1,8) marca, count(distinct d.aparelho) n, group_concat(distinct substr(d.aparelho,1,6)) aps, group_concat(distinct par.q) qs FROM pessoa_dia d JOIN par ON par.a = d.aparelho GROUP BY d.dia, d.marca ORDER BY d.dia DESC")
z('msg na rede do socio', W + "SELECT substr(m.marca,1,8) marca, " + T % 'm.criado_em' + " d FROM mensagens m WHERE m.marca IN (SELECT d.marca FROM pessoa_dia d JOIN par ON par.a = d.aparelho WHERE par.q = 'socio')")
z('rede limites', W + "SELECT l.dia, substr(l.marca,1,8) marca, l.tipo, substr(l.aparelho,1,6) a, " + T % 'l.em' + " d FROM limites_rede l JOIN par ON par.a = l.aparelho ORDER BY l.em DESC LIMIT 30")
z('pessoa dia', W + "SELECT d.dia, substr(d.marca,1,8) marca, substr(d.aparelho,1,6) a, " + T % 'd.em' + " d FROM pessoa_dia d JOIN par ON par.a = d.aparelho ORDER BY d.em DESC LIMIT 20")
z('mensagens deste nome', W + "SELECT m.id, " + T % 'm.criado_em' + " d, m.aparelho ap, m.versao v, substr(m.marca,1,8) marca, substr(m.texto,1,260) t, m.contato IS NOT NULL AND m.contato <> '' temcontato FROM mensagens m WHERE lower(trim(m.nome)) IN (SELECT n FROM par) ORDER BY m.criado_em")
z('todos com o nome', W + "SELECT substr(j.aparelho,1,6) a, j.av, " + T % 'j.em' + " em, " + T % 'g.primeiro' + " primeiro, g.partidas FROM jogadores_nome j LEFT JOIN jogadores g ON g.aparelho = j.aparelho WHERE lower(trim(j.nome)) IN (SELECT n FROM par)")
z('amigos', W + "SELECT substr(r.a,1,6) a, COUNT(*) n FROM rede_amigos r JOIN par ON par.a = r.a GROUP BY r.a")
z('sexo', W + "SELECT substr(r.aparelho,1,6) a, r.sx FROM perfil_sexo r JOIN par ON par.a = r.aparelho")
z('cliente asaas', W + "SELECT substr(x.aparelho,1,6) a, x.status, x.cliente IS NOT NULL c FROM assinaturas x JOIN par ON par.a = x.aparelho")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
