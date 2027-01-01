# ultima denuncia pelo cartao. So SELECT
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
B = "(SELECT b.de, b.para, b.em FROM rede_bloq b JOIN mensagens m ON m.criado_em = b.em WHERE m.texto LIKE 'Den%ncia pelo Cart%o%' ORDER BY m.id DESC LIMIT 1)"
T = "datetime((%s - 14400000)/1000,'unixepoch')"
z('bloqueio', f"SELECT {T % 'x.em'} AS quando, (SELECT nome FROM jogadores_nome WHERE aparelho = x.de) AS quem, (SELECT nome FROM jogadores_nome WHERE aparelho = x.para) AS alvo FROM {B} x")
z('recados', f"SELECT c.id, c.tipo, c.frase, c.estado, {T % 'c.em'} AS quando, c.de = x.para AS do_alvo FROM rede_chamados c, {B} x WHERE (c.de = x.para AND c.para = x.de) OR (c.de = x.de AND c.para = x.para) ORDER BY c.em")
z('encontros', f"SELECT e.juntos, e.juntos_v, e.va, e.vb, e.a = x.de AS a_quem, {T % 'e.em'} AS quando FROM rede_encontros e, {B} x WHERE (e.a = x.de AND e.b = x.para) OR (e.b = x.de AND e.a = x.para)")
z('alvo_bloqueado_por', f"SELECT COUNT(*) AS n, MIN({T % 'b.em'}) AS de, MAX({T % 'b.em'}) AS ate FROM rede_bloq b, {B} x WHERE b.para = x.para")
z('quem_bloqueou', f"SELECT COUNT(*) AS n FROM rede_bloq b, {B} x WHERE b.de = x.de")
z('alvo_mandou', f"SELECT c.tipo, c.frase, c.estado, COUNT(*) AS n, COUNT(DISTINCT c.para) AS gente, MIN({T % 'c.em'}) AS de, MAX({T % 'c.em'}) AS ate FROM rede_chamados c, {B} x WHERE c.de = x.para GROUP BY c.tipo, c.frase, c.estado")
z('alvo_pedidos', f"SELECT p.estado, COUNT(*) AS n FROM rede_pedidos p, {B} x WHERE p.de = x.para GROUP BY p.estado")
z('alvo_amigos', f"SELECT COUNT(*) AS n FROM rede_amigos f, {B} x WHERE f.a = x.para OR f.b = x.para")
z('alvo', f"SELECT j.partidas, {T % 'j.primeiro'} AS desde, {T % 'j.ultimo'} AS ultimo, EXISTS (SELECT 1 FROM planos p WHERE p.aparelho = j.aparelho AND p.ate > {A}) AS socio, EXISTS (SELECT 1 FROM bloqueios q WHERE q.aparelho = j.aparelho) AS bloqueado FROM jogadores j, {B} x WHERE j.aparelho = x.para")
z('denuncias_mesmo', f"SELECT m.id, m.status, {T % 'm.criado_em'} AS quando, m.texto FROM mensagens m, {B} x WHERE m.texto LIKE 'Den%ncia%' AND m.texto LIKE '%\"' || (SELECT nome FROM jogadores_nome WHERE aparelho = x.para) || '\"%' ORDER BY m.id DESC LIMIT 8")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
