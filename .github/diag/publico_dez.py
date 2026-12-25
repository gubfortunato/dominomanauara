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
# 23/12 (pedido do dono): impulsionamento do Reels, 23 a 27/12. Só SELECT, só totais por dia
INI = 1797393600000   # 16/12/2026 0h em Manaus
D = "date((j.primeiro - 14400000) / 1000, 'unixepoch')"
JN = f"j.primeiro >= {INI} AND j.semente = 0 AND " + "j.aparelho NOT LIKE 'teste-%' AND j.aparelho NOT IN (SELECT da.aparelho FROM dono_aparelhos da)"
JS = "EXISTS (SELECT 1 FROM planos pl WHERE pl.aparelho = j.aparelho AND pl.desde < j.primeiro - 600000)"   # sócio antigo que só trocou de aparelho
import urllib.request as _u
def _p(u):
    r = _u.urlopen(_u.Request(u, headers={'User-Agent': 'Mozilla/5.0 (iPhone) Safari/604.1', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
z('agora', "SELECT datetime((unixepoch()*1000-14400000)/1000,'unixepoch') AS manaus")
for rodada in range(6):
    try:
        ms = json.loads(_p('https://api.gubfort.workers.dev/vivo/mesas')[1]).get('mesas') or []
        add('mesas %d' % rodada, [{'rapidas': sum(1 for v in ms if v.get('publica')), 'amigos': sum(1 for v in ms if v.get('publica') is False), 'gente': sum(v.get('on') or 0 for v in ms), 'vagas': sum(v.get('livres') or 0 for v in ms)}])
    except Exception as e: add('mesas', [{'erro': repr(e)[:200]}])
    time.sleep(20)
z('mesas criadas nos ultimos 15 min', "SELECT strftime('%H:%M', (criado_em-14400000)/1000,'unixepoch') AS h, COUNT(*) AS n FROM mesas_criadas WHERE criado_em > unixepoch()*1000-15*60000 GROUP BY h ORDER BY h")
z('presenca', "SELECT tela, modo, COUNT(*) AS n FROM presenca WHERE visto_em > (unixepoch()*1000-120000) GROUP BY tela, modo")
z('partidas rapidas por hora: acessos', "SELECT dia, hora, online, offline, medidas FROM jogo_hora ORDER BY dia, hora")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
