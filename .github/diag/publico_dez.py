# totais do suporte. So SELECT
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
# so totais do suporte (sem nome, sem texto, sem aparelho)
import re, unicodedata
def sa(t): return unicodedata.normalize('NFD', str(t or '').lower()).encode('ascii', 'ignore').decode()
ms = q("SELECT m.id AS id, m.texto AS texto, m.criado_em AS em FROM mensagens m WHERE m.criado_em > " + str(A - 45 * 86400000))
R = [('conta/codigo perdido', r'codigo|troquei de (celular|aparelho)|outro (celular|aparelho)|perdi (a|minha|meu)|sumiu|recuper|minha conta|trazer'), ('pagamento/plano', r'pag(o|uei|ar|amento)|pix|cartao|plano|socio|renov|cancel|cobr'), ('erro/travou', r'trav|erro|bug|nao (abre|carrega|entra|funciona|consigo)|caiu|desconect|lento'), ('denuncia', r'denunc|ofens|xing|palavr'), ('ideia/pedido', r'podia|poderia|deveria|gostaria|sugest|ideia|colocar|coloca|queria|falta'), ('regra/duvida', r'\?|como|regra|onde|porque|por que|conta ponto'), ('elogio', r'parabens|otimo|bom|adorei|gost|show|top|massa|legal|excelente')]
c = {}; sem = {}
for m in ms:
    t = re.sub(r'^.*opiniao pedida na tela\)[^\n]*\n?', '', sa(m.get('texto'))); k = next((n for n, r in R if re.search(r, t)), 'outros'); c[k] = c.get(k, 0) + 1
    w = int((A - (m.get('em') or A)) / (7 * 86400000)); sem[w] = sem.get(w, 0) + 1
add('por assunto 45 dias', [c]); add('por semana (0 = esta)', [sem])
rs = q("SELECT s.msg AS msg, MIN(s.em) - MAX(m.criado_em) AS d FROM suporte s JOIN mensagens m ON m.id = s.msg WHERE s.de = 'd' AND m.criado_em > " + str(A - 45 * 86400000) + " GROUP BY s.msg")
ds = sorted((r.get('d') or 0) / 3600000 for r in rs if r.get('d')); add('resposta em horas', [{'n': len(ds), 'mediana': round(ds[len(ds) // 2], 1) if ds else None, 'mais de 12h': sum(1 for d in ds if d > 12)}])
z('planos pagos valendo com quem pagou conhecido', "SELECT COUNT(*) AS n, SUM(CASE WHEN EXISTS (SELECT 1 FROM pedidos d JOIN pagadores g ON g.pedido = d.id WHERE d.aparelho = p.aparelho AND d.status = 'pago' AND g.pessoa IS NOT NULL) THEN 1 ELSE 0 END) AS com_cpf FROM planos p WHERE p.ate > " + str(A) + " AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago')")
z('pessoas com plano valendo em 2 ou mais codigos', "SELECT COUNT(*) AS n FROM (SELECT g.pessoa FROM pagadores g JOIN pedidos d ON d.id = g.pedido JOIN planos p ON p.aparelho = d.aparelho WHERE p.ate > " + str(A) + " AND g.pessoa IS NOT NULL GROUP BY g.pessoa HAVING COUNT(DISTINCT p.codigo) > 1)")
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
