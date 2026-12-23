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
# 23/12 17h (dono: "Pelo movimento do social, acha que vai ser sucesso?"). So contas, sem apelido nem aparelho. So SELECT
D="(SELECT aparelho FROM dono_aparelhos)"
z('conta do dia', "SELECT tipo, n FROM rede_dia WHERE dia = '2026-12-23' ORDER BY tipo")
z('chamados por estado', "SELECT tipo, estado, COUNT(*) AS n FROM rede_chamados GROUP BY tipo, estado")
z('guardado', "SELECT (SELECT COUNT(*) FROM rede_gente) AS gente, (SELECT COUNT(*) FROM rede_encontros) AS pares, (SELECT COUNT(*) FROM (SELECT a FROM rede_encontros UNION SELECT b FROM rede_encontros)) AS jogaram_com_gente, (SELECT COUNT(*) FROM rede_encontros WHERE juntos + va + vb > 1) AS pares_repetidos, (SELECT COUNT(*) FROM rede_amigos) AS amizades, (SELECT COUNT(*) FROM rede_off) AS desligados, (SELECT COUNT(*) FROM rede_bloq) AS bloqueios")
z('pedidos', "SELECT estado, COUNT(*) AS n, COUNT(DISTINCT de) AS quem_pediu, COUNT(DISTINCT para) AS quem_recebeu FROM rede_pedidos GROUP BY estado")
z('maior pedinte', "SELECT MAX(n) AS maior FROM (SELECT COUNT(*) AS n FROM rede_pedidos GROUP BY de)")
z('pedidos esperando: a pessoa voltou ao jogo depois?', "SELECT COUNT(*) AS esperando, SUM(EXISTS (SELECT 1 FROM jogadores j WHERE j.aparelho = q.para AND j.ultimo > q.em + 120000)) AS voltou FROM rede_pedidos q WHERE estado = 'aberto'")
z('dono no meio', f"SELECT (SELECT COUNT(*) FROM rede_amigos WHERE a IN {D} OR b IN {D}) AS amizades_do_dono, (SELECT COUNT(*) FROM rede_pedidos WHERE de IN {D}) AS pedidos_do_dono")
z('com amigo', "SELECT COUNT(*) AS aparelhos_com_amigo, SUM(avisa) AS com_avisos FROM (SELECT g.ap, EXISTS (SELECT 1 FROM avisos_id i JOIN avisos v ON v.endpoint = i.endpoint WHERE i.aparelho = g.ap) AS avisa FROM (SELECT a AS ap FROM rede_amigos UNION SELECT b FROM rede_amigos) g)")
z('por hora', "SELECT strftime('%H', (em - 14400000) / 1000, 'unixepoch') AS h, COUNT(*) AS n, SUM(t = 'amigo') AS amizades FROM (SELECT em, 'pedido' AS t FROM rede_pedidos UNION ALL SELECT em, 'amigo' FROM rede_amigos) GROUP BY h ORDER BY h")
z('ativos hoje', f"SELECT COUNT(*) AS n FROM jogadores WHERE ultimo > {A} - 3*3600000 AND {FORA}")
add('versao no ar', [pega('https://dominomanauara.com.br/versao.txt')])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
