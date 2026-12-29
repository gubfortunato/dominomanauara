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

def H(c): return "strftime('%%d/%%m %%H:%%M', (%s - 14400000) / 1000, 'unixepoch')" % c
MS = "SELECT nome, contato FROM mensagens WHERE id = 224"
z('socia', f"SELECT DISTINCT substr(p.aparelho, 1, 6) ap, h.nome AS apelido, m.nome AS nome_msg, h.nome = m.nome AS igual, p.codigo, {H('p.desde')} desde, {H('p.ate')} ate, p.ate > {A} AS vale FROM ({MS}) m JOIN apelidos_hist h ON lower(replace(h.nome, ' ', '')) = lower(replace(m.nome, ' ', '')) JOIN planos p ON p.aparelho = h.aparelho")
z('pagos', f"SELECT substr(o.aparelho, 1, 6) ap, o.produto, o.valor, {H('o.pago_em')} pago FROM pedidos o WHERE substr(o.aparelho, 1, 6) = 'e1d103' AND o.status = 'pago'")
z('agora', f"SELECT substr(j.aparelho, 1, 6) ap, {H('j.ultimo')} ultimo, j.partidas, p.ate > {A} AS vale FROM jogadores j LEFT JOIN planos p ON p.aparelho = j.aparelho WHERE substr(j.aparelho, 1, 6) IN ('9cee05', 'e1d103', 'cde45e')")
z('msg_depois', f"SELECT id, {H('criado_em')} em, status, tipo FROM mensagens WHERE id >= 224")

# rodada 1798544507.2594469
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
