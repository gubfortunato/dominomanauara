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
try:
    st, c = _p('https://api.gubfort.workers.dev/vivo/mesas'); j = json.loads(c); f = j.get('fora') or {}; ms = f.get('mesas') or []
    add('conferencia', [{'st': st, 'online': len(j.get('mesas') or []), 'offline_n': f.get('n'), 'offline_cartoes': len(ms), 'campos': sorted({k for x in ms for k in x}), 'com_mesa': sum(bool(x.get('mesa')) for x in ms), 'com_avatar': sum(bool(x.get('av')) for x in ms)}])
except Exception as e: add('conferencia', [{'erro': repr(e)[:200]}])
add('site', [{'versao': _p('https://dominomanauara.com.br/versao.txt?x=1')[1].strip(), 'privacidade_nova': 'Quem está jogando offline, com internet' in _p('https://dominomanauara.com.br/privacidade.html?x=1')[1]}])
z('presenca offline', "SELECT COUNT(*) AS n, SUM(menor) AS menores, SUM(nome IS NULL) AS sem_nome FROM presenca WHERE visto_em > (unixepoch()*1000-120000) AND tela='game' AND modo='off' AND aparelho NOT LIKE 'teste-%'")

z('jogo_hora', "SELECT hora, online, offline, medidas, online_max, offline_max FROM jogo_hora WHERE dia='2026-12-24' ORDER BY hora DESC LIMIT 5")
z('presenca agora', "SELECT tela, modo, COUNT(*) AS n FROM presenca WHERE visto_em > (unixepoch()*1000-120000) AND aparelho NOT LIKE 'teste-%' GROUP BY tela, modo ORDER BY n DESC")

open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
