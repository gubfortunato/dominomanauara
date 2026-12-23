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
# 23/12: conferir a rede de jogadores (3.63.93) logo depois de publicar. So contas, sem apelido nem aparelho. So SELECT
z('tabelas', "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'rede_%'")
z('gente', "SELECT COUNT(*) AS n, SUM(cartao IS NOT NULL) AS cartoes FROM rede_gente")
z('encontros', "SELECT COUNT(*) AS pares, SUM(juntos + va + vb) AS partidas FROM rede_encontros")
z('pedidos', "SELECT estado, COUNT(*) AS n FROM rede_pedidos GROUP BY estado")
z('amigos e chamados', "SELECT (SELECT COUNT(*) FROM rede_amigos) AS amizades, (SELECT COUNT(*) FROM rede_chamados) AS chamados, (SELECT COUNT(*) FROM rede_bloq) AS bloqueios, (SELECT COUNT(*) FROM rede_off) AS desligados")
z('partidas na ultima hora', f"SELECT COUNT(*) AS n FROM presenca WHERE visto_em > {A-300000}")
add('versao no ar', [pega('https://dominomanauara.com.br/versao.txt')])
add('api /rede com aparelho invalido', [pega('https://api.gubfort.workers.dev/rede?aparelho=x')])
add('api /ranking', [str(pega('https://api.gubfort.workers.dev/ranking?aparelho=x'))[:60]])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
