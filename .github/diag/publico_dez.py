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

z('dias', "SELECT dia, SUM(n) n FROM reacao_uso WHERE dia >= '2026-12-12' GROUP BY dia ORDER BY dia")
z('ks', "SELECT k, SUM(CASE WHEN dia='2026-12-26' THEN n ELSE 0 END) hoje, SUM(CASE WHEN dia='2026-12-19' THEN n ELSE 0 END) sab FROM reacao_uso WHERE dia IN ('2026-12-26','2026-12-19') GROUP BY k ORDER BY hoje DESC")
z('horas', "SELECT dia, hora, online, offline, medidas FROM jogo_hora WHERE dia IN ('2026-12-26','2026-12-19','2026-12-25') ORDER BY dia, hora")
z('partidas', "SELECT dia, SUM(n) n, COUNT(*) ap FROM partidas_dia WHERE dia >= '2026-12-18' GROUP BY dia ORDER BY dia")
z('msgs', "SELECT tipo, strftime('%H:%M', (criado_em - 14400000) / 1000, 'unixepoch') h, versao, marca, texto FROM mensagens WHERE criado_em >= 1798312855815 ORDER BY criado_em")
z('nmsg', "SELECT date((criado_em - 14400000) / 1000, 'unixepoch') d, COUNT(*) n FROM mensagens WHERE criado_em >= 1797393600000 GROUP BY d ORDER BY d")
z('versao', "SELECT versao, COUNT(*) n FROM mensagens WHERE versao LIKE '3.64.%' GROUP BY versao ORDER BY versao DESC LIMIT 6")

# rodada 1798331726.6094422
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
