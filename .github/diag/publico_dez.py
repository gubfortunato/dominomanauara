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
# 23/12 21h28: o placar da Quarta parado: regra ou defeito? So contas, sem nome nem numero de mesa. So SELECT
z('agora', "SELECT datetime('now','-4 hours') AS manaus")
z('jogando online agora: rapida ou amigos', "SELECT CASE WHEN detalhe LIKE '%ápida%' OR detalhe LIKE '%apida%' OR detalhe LIKE '%publica%' THEN 'rapida' WHEN detalhe IS NULL OR detalhe = '' THEN 'sem detalhe' WHEN detalhe LIKE '%amigo%' THEN 'amigos' ELSE 'outro' END AS tipo, COUNT(*) AS n FROM presenca WHERE visto_em > (strftime('%s','now') * 1000 - 150000) AND modo = 'on' AND aparelho NOT LIKE 'teste-%' GROUP BY tipo")
z('formato do detalhe (so letras)', "SELECT DISTINCT substr(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(COALESCE(detalhe,'-'),'0','#'),'1','#'),'2','#'),'3','#'),'4','#'),'5','#'),'6','#'),'7','#'),'8','#'),'9','#'),1,14) AS d FROM presenca WHERE visto_em > (strftime('%s','now') * 1000 - 150000) AND modo = 'on' LIMIT 6")
z('duplas da quarta por hora da ultima partida', "SELECT dia, strftime('%H',(em-14400000)/1000,'unixepoch') AS h, COUNT(*) AS duplas, SUM(partidas) AS partidas FROM quarta_duplas WHERE dia >= '2026-12-02' GROUP BY dia, h ORDER BY dia, h")
z('partidas com amigos de hoje e das quartas (sem plano)', "SELECT dia, SUM(partidas) AS partidas, SUM(mesas) AS mesas, SUM(partidas > 0) AS aparelhos FROM limites WHERE dia IN ('2026-12-16','2026-12-22','2026-12-23') GROUP BY dia")
z('quarta de hoje', "SELECT COUNT(*) AS duplas, SUM(partidas) AS partidas, datetime((MAX(em)-14400000)/1000,'unixepoch') AS ultima FROM quarta_duplas WHERE dia = '2026-12-23'")
z('quarta: sem plano na mesa de socio', "SELECT dia, COUNT(*) AS aparelhos, SUM(n) AS partidas FROM quarta_jog WHERE dia >= '2026-12-16' GROUP BY dia")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
