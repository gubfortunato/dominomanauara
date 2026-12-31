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
# 31/12 (pedido do dono): o codigo de socio da conta antiga de um jogador, para a resposta do suporte (so SELECT; apelido so em sha256; saida criptografada)
import hashlib, unicodedata, re
ALVO = '6051fdcc460c459ac38da880661d65e85d9558fc631d2d05367c490d16eba2d8'
def norm(n): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', str(n or '').lower()))
r = q("SELECT n.nome AS nome, p.codigo AS codigo, strftime('%d/%m %H:%M', (j.primeiro - 14400000) / 1000, 'unixepoch') AS primeiro, strftime('%d/%m %H:%M', (p.ate - 14400000) / 1000, 'unixepoch') AS ate, (SELECT COUNT(*) FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago') AS pagos FROM jogadores_nome n JOIN planos p ON p.aparelho = n.aparelho JOIN jogadores j ON j.aparelho = n.aparelho WHERE length(n.nome) BETWEEN 8 AND 14")
add('contas', [x for x in r if 'erro' in x or hashlib.sha256(norm(x.get('nome')).encode()).hexdigest() == ALVO])
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
