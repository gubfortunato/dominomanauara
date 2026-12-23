# 22/12: conferir as reguas do painel da auditoria das 21h (pedido do dono). Só SELECT, só contas, sem nome de Turma. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
import urllib.request
def pega(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'https://dominomanauara.com.br'}), timeout=20); return r.status, r.read().decode()
    except Exception as e: return 0, repr(e)[:300]
M = "date((%s - 14400000) / 1000, 'unixepoch')"
P = M % 'pago_em'
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
COM = "strftime('%s','2026-12-21 21:46:00')*1000"
add('assinaturas ativas', q("SELECT COUNT(*) n, COUNT(DISTINCT aparelho) ap FROM assinaturas WHERE status='ativa' AND aparelho NOT LIKE 'teste-%'"))
add('assinante que pagou outro plano desde 21/12 17h46', q(f"SELECT d.produto, d.valor, datetime(d.pago_em/1000-14400,'unixepoch') em, a.produto assin FROM pedidos d JOIN assinaturas a ON a.aparelho=d.aparelho AND a.status='ativa' WHERE d.status='pago' AND d.pago_em > {COM} AND a.pedido <> d.id"))
add('vendas desde entao', q(f"SELECT COUNT(*) n FROM pedidos WHERE status='pago' AND pago_em > {COM}"))
add('assinante que abriu checkout e nao pagou', q(f"SELECT COUNT(*) n FROM pedidos d JOIN assinaturas a ON a.aparelho=d.aparelho AND a.status='ativa' WHERE d.status<>'pago' AND d.criado_em > {COM}"))
add('socios que abriram o app desde entao', q(f"SELECT COUNT(*) n FROM planos p WHERE p.ate > {A} AND p.aparelho NOT LIKE 'teste-%' AND p.aparelho IN (SELECT aparelho FROM jogadores WHERE ultimo > {COM})"))
add('mensagens de suporte sobre codigo ou plano', q(f"SELECT COUNT(*) n FROM mensagens WHERE criado_em > {COM} AND (lower(texto) LIKE '%codigo%' OR lower(texto) LIKE '%código%' OR lower(texto) LIKE '%renov%' OR lower(texto) LIKE '%sócio%' OR lower(texto) LIKE '%socio%')"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
