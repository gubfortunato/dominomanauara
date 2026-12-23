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
# 23/12: conferir a conta por dia da rede (3.63.96). So contas, sem apelido nem aparelho. So SELECT
z('conta do dia', "SELECT dia, tipo, n FROM rede_dia ORDER BY dia, tipo")
z('guardado', "SELECT (SELECT COUNT(*) FROM rede_gente) AS gente, (SELECT COUNT(*) FROM rede_encontros) AS pares, (SELECT COUNT(*) FROM rede_amigos) AS amizades, (SELECT COUNT(*) FROM rede_pedidos WHERE estado = 'aberto') AS esperando, (SELECT COUNT(*) FROM rede_pedidos WHERE estado = 'nao') AS nao, (SELECT COUNT(*) FROM rede_chamados WHERE tipo = 'mesa') AS chamados, (SELECT COUNT(*) FROM rede_chamados WHERE tipo = 'recado') AS recados, (SELECT COUNT(*) FROM rede_off) AS desligados")
z('chamados por estado', "SELECT tipo, estado, COUNT(*) AS n FROM rede_chamados GROUP BY tipo, estado")
z('ativos', f"SELECT (SELECT COUNT(*) FROM jogadores WHERE ultimo > {A-7*86400000} AND {FORA}) AS ativos, (SELECT COUNT(*) FROM jogadores WHERE ultimo > {A-7*86400000} AND {FORA} AND aparelho IN (SELECT a FROM rede_amigos UNION SELECT b FROM rede_amigos)) AS com_amigo")
add('painel sem chave', [pega('https://api.gubfort.workers.dev/dono/rede')])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
