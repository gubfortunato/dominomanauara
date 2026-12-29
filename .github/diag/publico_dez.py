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

z('onde', "SELECT id, status, aparelho, versao FROM mensagens WHERE id IN (217, 220, 221, 224)")
z('plano_ainda', f"SELECT substr(aparelho, 1, 6) ap, ate > {A} AS vale, length(codigo) tam FROM planos WHERE substr(aparelho, 1, 6) IN ('e1d103','9cee05','cde45e','43cfb2','58daa9')")
z('pag_novos', f"SELECT date((o.pago_em - 14400000) / 1000, 'unixepoch') dia, COUNT(*) n, SUM(o.valor) v, SUM(pg.pessoa IS NULL) sem_pessoa FROM pedidos o LEFT JOIN pagadores pg ON pg.pedido = o.id WHERE o.status = 'pago' AND o.pago_em >= 1797998400000 GROUP BY dia")

# rodada 1798543779.4487798
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
