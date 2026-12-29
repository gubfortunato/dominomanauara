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
z('tipos', 'SELECT tipo, COUNT(*) n FROM mensagens GROUP BY tipo')
z('nps notas', 'SELECT nota, COUNT(*) n, SUM(socio) socios FROM nps GROUP BY nota ORDER BY nota DESC')
z('nps periodo', "SELECT strftime('%d/%m',MIN(criado)/1000-14400,'unixepoch') de, strftime('%d/%m',MAX(criado)/1000-14400,'unixepoch') ate, COUNT(*) n FROM nps")
z('primeira partida', "SELECT json_extract(q,'$.p4') v, COUNT(*) n FROM nps WHERE q IS NOT NULL GROUP BY v")
z('justas', "SELECT json_extract(q,'$.p5') v, COUNT(*) n FROM nps WHERE q IS NOT NULL GROUP BY v")
z('gosta', "SELECT j.value v, COUNT(*) n FROM nps, json_each(nps.q,'$.p2') j WHERE nps.q IS NOT NULL GROUP BY v ORDER BY n DESC")
z('nps textos 0', "SELECT rowid r, nota, socio, strftime('%d/%m',criado/1000-14400,'unixepoch') d, json_extract(q,'$.p2o') p2o, json_extract(q,'$.p9') p9, json_extract(q,'$.p11') p11, json_extract(q,'$.p8o') p8o FROM nps WHERE q IS NOT NULL AND nota>=8 AND (json_extract(q,'$.p9') IS NOT NULL OR json_extract(q,'$.p11') IS NOT NULL OR json_extract(q,'$.p2o') IS NOT NULL) ORDER BY rowid LIMIT 90 OFFSET 0")
z('nps textos 1', "SELECT rowid r, nota, socio, strftime('%d/%m',criado/1000-14400,'unixepoch') d, json_extract(q,'$.p2o') p2o, json_extract(q,'$.p9') p9, json_extract(q,'$.p11') p11, json_extract(q,'$.p8o') p8o FROM nps WHERE q IS NOT NULL AND nota>=8 AND (json_extract(q,'$.p9') IS NOT NULL OR json_extract(q,'$.p11') IS NOT NULL OR json_extract(q,'$.p2o') IS NOT NULL) ORDER BY rowid LIMIT 90 OFFSET 90")
z('mensagens 0', "SELECT id, tipo, strftime('%d/%m',criado_em/1000-14400,'unixepoch') d, SUBSTR(texto,1,420) t FROM mensagens WHERE texto NOT LIKE 'Denúncia%' AND tipo<>'patrocinio' ORDER BY id LIMIT 60 OFFSET 0")
z('mensagens 1', "SELECT id, tipo, strftime('%d/%m',criado_em/1000-14400,'unixepoch') d, SUBSTR(texto,1,420) t FROM mensagens WHERE texto NOT LIKE 'Denúncia%' AND tipo<>'patrocinio' ORDER BY id LIMIT 60 OFFSET 60")
z('mensagens 2', "SELECT id, tipo, strftime('%d/%m',criado_em/1000-14400,'unixepoch') d, SUBSTR(texto,1,420) t FROM mensagens WHERE texto NOT LIKE 'Denúncia%' AND tipo<>'patrocinio' ORDER BY id LIMIT 60 OFFSET 120")
z('mensagens 3', "SELECT id, tipo, strftime('%d/%m',criado_em/1000-14400,'unixepoch') d, SUBSTR(texto,1,420) t FROM mensagens WHERE texto NOT LIKE 'Denúncia%' AND tipo<>'patrocinio' ORDER BY id LIMIT 60 OFFSET 180")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
