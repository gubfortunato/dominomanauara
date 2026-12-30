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

V="MAX(COALESCE((SELECT j.ultimo FROM jogadores j WHERE j.aparelho = m.aparelho), 0), COALESCE((SELECT p.visto_em FROM presenca p WHERE p.aparelho = m.aparelho), 0))"
A=int(time.time()*1000)
z('turmas total e com gente', "SELECT (SELECT COUNT(*) FROM turmas) t, (SELECT COUNT(DISTINCT turma) FROM turma_membros) com_gente, (SELECT COUNT(*) FROM turma_membros) membros")
z('por tamanho (ativos 14 dias)', f"SELECT membros, at14, at7, COUNT(*) n FROM (SELECT turma, COUNT(*) membros, SUM({V} > {A-14*86400000}) at14, SUM({V} > {A-7*86400000}) at7 FROM turma_membros m GROUP BY turma) GROUP BY 1,2,3 ORDER BY at14 DESC, membros DESC LIMIT 80")
z('membros socios', f"SELECT COUNT(*) n FROM turma_membros m JOIN planos p ON p.aparelho = m.aparelho WHERE p.ate > {A}")
z('partidas_dia', "SELECT dia, COUNT(*) aparelhos, SUM(n) partidas FROM partidas_dia WHERE dia >= '2026-12-24' GROUP BY dia ORDER BY dia")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
