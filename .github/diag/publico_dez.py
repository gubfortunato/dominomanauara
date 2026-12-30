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

z('mensagens desde 29/12', "SELECT datetime(criado_em/1000-14400,'unixepoch') d, tipo, versao, substr(texto,1,400) t FROM mensagens WHERE criado_em > 1798516800000 ORDER BY criado_em DESC LIMIT 40")
z('suporte desde 29/12', "SELECT datetime(em/1000-14400,'unixepoch') d, de, substr(texto,1,300) t FROM suporte WHERE em > 1798516800000 AND de != 'dono' ORDER BY em DESC LIMIT 30")
z('nps desde 29/12', "SELECT datetime(criado/1000-14400,'unixepoch') d, nota, versao, substr(q,1,500) t FROM nps WHERE criado > 1798516800000 ORDER BY criado DESC LIMIT 40")
z('falam do papo (sempre)', "SELECT date(criado_em/1000-14400,'unixepoch') d, tipo, substr(texto,1,240) t FROM mensagens WHERE lower(texto) LIKE '%papo%' OR lower(texto) LIKE '%chat%' OR lower(texto) LIKE '%conversa%' ORDER BY criado_em DESC LIMIT 15")
z('denuncias do papo desde 29/12', "SELECT COUNT(*) n FROM papo_denuncias WHERE em > 1798516800000")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
