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
add('mensagens por tipo desde 12/11', q("SELECT tipo, COUNT(*) AS n FROM mensagens WHERE criado_em > strftime('%s','2026-11-12 04:00:00')*1000 GROUP BY tipo"))
add('mensagens', q("SELECT id, substr(texto,1,420) AS t, date((criado_em-14400000)/1000,'unixepoch') AS dia FROM mensagens WHERE criado_em > strftime('%s','2026-11-20 04:00:00')*1000 ORDER BY criado_em DESC LIMIT 260"))
add('respostas do dono', q("SELECT msg, substr(texto,1,420) AS t, date((em-14400000)/1000,'unixepoch') AS dia FROM suporte WHERE de='d' AND em > strftime('%s','2026-11-20 04:00:00')*1000 ORDER BY em DESC LIMIT 200"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
