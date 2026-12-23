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
# 23/12 (dono: "Vamos estruturar isso muito bem", moedas e rede social): só contas, para dimensionar. Só SELECT; sem apelido nem aparelho
J="j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT da.aparelho FROM dono_aparelhos da)"
z('ativos 7 dias', f"SELECT COUNT(*) AS n, SUM(COALESCE(n.menor,0)=1) AS menores, SUM(n.aparelho IS NULL) AS sem_cadastro, SUM(p.ate > {A}) AS socios FROM jogadores j LEFT JOIN jogadores_nome n ON n.aparelho=j.aparelho LEFT JOIN planos p ON p.aparelho=j.aparelho WHERE {J} AND j.ultimo > {A-7*86400000}")
z('ativos 30 dias', f"SELECT COUNT(*) AS n, SUM(COALESCE(n.menor,0)=1) AS menores, SUM(p.ate > {A}) AS socios FROM jogadores j LEFT JOIN jogadores_nome n ON n.aparelho=j.aparelho LEFT JOIN planos p ON p.aparelho=j.aparelho WHERE {J} AND j.ultimo > {A-30*86400000}")
z('turmas', "SELECT COUNT(*) AS turmas, SUM(n) AS membros, SUM(n>=3) AS com3, SUM(n>=5) AS com5, MAX(n) AS maior FROM (SELECT t.codigo, (SELECT COUNT(*) FROM turma_membros m WHERE m.turma=t.codigo) AS n FROM turmas t)")
z('membros ativos 7d', f"SELECT COUNT(*) AS n FROM turma_membros m JOIN jogadores j ON j.aparelho=m.aparelho WHERE j.ultimo > {A-7*86400000}")
z('duelos 30d', "SELECT estado, COUNT(*) AS n, SUM(partidas>0) AS com_partida, COUNT(DISTINCT de) AS quem FROM duelos GROUP BY estado")
z('duelo pares', "SELECT COUNT(*) AS pares, SUM(va+vb) AS partidas FROM duelo_placar")
z('fotos', "SELECT status, COUNT(*) AS n FROM fotos GROUP BY status")
z('papo denuncias', "SELECT COUNT(*) AS n FROM papo_denuncias")
for t in ('segunda','intervalo','sexta','sabado','hh'): z('evento '+t, f"SELECT dia, COUNT(*) AS n, SUM(partidas) AS partidas FROM {t}_placar WHERE {FORA} GROUP BY dia ORDER BY dia DESC LIMIT 4")
z('quinta', "SELECT semana, COUNT(*) AS n, SUM(vitorias) AS vit FROM quinta_placar GROUP BY semana ORDER BY semana DESC LIMIT 4")
z('reacoes 7d', "SELECT dia, SUM(n) AS n FROM reacao_uso GROUP BY dia ORDER BY dia DESC LIMIT 7")
z('mesmo dono: apelidos em mais de um aparelho 30d', f"SELECT COUNT(*) AS apelidos, SUM(k) AS aparelhos FROM (SELECT lower(n.nome) AS a, COUNT(*) AS k FROM jogadores_nome n JOIN jogadores j ON j.aparelho=n.aparelho WHERE j.ultimo > {A-30*86400000} GROUP BY a HAVING k>1)")
z('burlas 30d', "SELECT tipo, COUNT(DISTINCT aparelho) AS n FROM burlas GROUP BY tipo")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
