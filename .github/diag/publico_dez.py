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

z('rede por dia', "SELECT dia, group_concat(tipo || '=' || n, ' ') x FROM rede_dia WHERE dia >= '2026-12-24' GROUP BY dia ORDER BY dia")
z('amizades', "SELECT COUNT(*)/2 pares, COUNT(DISTINCT a) gente FROM rede_amigos")
z('chamados estado', "SELECT tipo, estado, COUNT(*) n FROM rede_chamados WHERE em > (strftime('%s','now')-7*86400)*1000 GROUP BY tipo, estado")
z('jogo_hora 28 e 29', "SELECT dia, group_concat(hora || 'h:' || online || '/' || offline, ' ') x FROM (SELECT dia, hora, online, offline FROM jogo_hora WHERE dia IN ('2026-12-28','2026-12-29','2026-12-30') ORDER BY dia, hora) GROUP BY dia")
z('pico_hora', "SELECT dia, group_concat(hora || 'h:' || maximo, ' ') x FROM (SELECT dia, hora, maximo FROM pico_hora WHERE dia >= '2026-12-28' ORDER BY dia, hora) GROUP BY dia")
z('mesas_dia', "SELECT dia, group_concat(tipo || '=' || n, ' ') x FROM mesas_dia WHERE dia >= '2026-12-26' GROUP BY dia ORDER BY dia")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
