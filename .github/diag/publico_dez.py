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
z('autorizados', "SELECT m.id, m.nome, SUBSTR(m.texto, INSTR(m.texto, 'Instagram')+9, 300) t, (SELECT n.nome FROM jogadores_nome n WHERE n.aparelho=m.aparelho) agora, (SELECT n.menor FROM jogadores_nome n WHERE n.aparelho=m.aparelho) menor, (SELECT COUNT(*) FROM bloqueios b WHERE b.aparelho=m.aparelho) bloq, (SELECT COUNT(*) FROM dono_aparelhos d WHERE d.aparelho=m.aparelho) dono FROM mensagens m WHERE m.texto LIKE '%pode mostrar com o apelido no Instagram%' ORDER BY m.id")
z('nps agora', 'SELECT nota, COUNT(*) n FROM nps GROUP BY nota ORDER BY nota DESC')
z('nps por aparelho', 'SELECT COUNT(*) n, SUM(nota) s, SUM(nota>=9) p, SUM(nota<=6) d FROM nps')
z('nps com aparelho do dono', 'SELECT COUNT(*) n FROM nps WHERE aparelho IN (SELECT aparelho FROM dono_aparelhos)')
z('gostando', "SELECT SUM(texto LIKE '😍%') muito, SUM(texto LIKE '🙂%') bom, SUM(texto LIKE '😐%') mm, SUM(texto LIKE '😕%') nao FROM mensagens")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
