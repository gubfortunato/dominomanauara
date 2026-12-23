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
# 23/12: conferir a 3.64.0 (lista da Turma nos amigos). So contas, sem apelido, Turma nem aparelho. So SELECT
z('conta do dia', "SELECT tipo, n FROM rede_dia WHERE dia = '2026-12-23' ORDER BY tipo")
z('consulta da turma: quantos aparelhos teriam alguem para adicionar', f"""SELECT COUNT(DISTINCT eu.aparelho) AS aparelhos, COUNT(*) AS sugestoes FROM turma_membros eu JOIN turma_membros m ON m.turma = eu.turma AND m.aparelho <> eu.aparelho JOIN turmas t ON t.codigo = eu.turma
 JOIN jogadores j ON j.aparelho = m.aparelho JOIN jogadores je ON je.aparelho = eu.aparelho LEFT JOIN jogadores_nome n ON n.aparelho = m.aparelho LEFT JOIN presenca p ON p.aparelho = m.aparelho LEFT JOIN planos s ON s.aparelho = m.aparelho
 WHERE j.ultimo > {A-30*86400000} AND je.ultimo > {A-7*86400000} AND COALESCE(n.menor, 0) <> 1 AND COALESCE(p.menor, 0) <> 1""")
z('chamados', "SELECT tipo, estado, COUNT(*) AS n FROM rede_chamados GROUP BY tipo, estado")
z('esperando', "SELECT COUNT(*) AS n FROM rede_pedidos WHERE estado = 'aberto'")
add('no ar', [pega('https://dominomanauara.com.br/versao.txt')])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
