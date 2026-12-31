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
# 31/12 (pedido do dono): conta de um jogador que pediu ajuda para recuperar (so SELECT; o apelido so em sha256; a saida vai criptografada)
import hashlib, unicodedata, re
ALVO = '6051fdcc460c459ac38da880661d65e85d9558fc631d2d05367c490d16eba2d8'
def norm(n): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', str(n or '').lower()))
achados = {}
for tab in ('jogadores_nome', 'ranking', 'presenca'):
    r = q("SELECT DISTINCT aparelho, nome FROM " + tab + " WHERE length(nome) BETWEEN 8 AND 14"); time.sleep(3)
    if r and 'erro' in r[0]: add('erro ' + tab, r); continue
    for x in r:
        if hashlib.sha256(norm(x['nome']).encode()).hexdigest() == ALVO: achados.setdefault(x['aparelho'], set()).add(tab + ':' + str(x['nome']))
add('achados', [[i, sorted(v)] for i, v in enumerate(achados.values())])
def T(c): return "strftime('%d/%m %H:%M', (" + c + " - 14400000) / 1000, 'unixepoch') AS " + c
for i, a in enumerate(achados):
    w = "WHERE aparelho = '" + a.replace("'", "") + "'"
    for t, sql in (('plano', "SELECT " + T('ate') + ", " + T('desde') + " FROM planos " + w),
        ('pedidos', "SELECT produto, valor, status, " + T('criado_em') + ", " + T('pago_em') + " FROM pedidos " + w + " ORDER BY criado_em DESC LIMIT 12"),
        ('assinaturas', "SELECT status, produto, valor, " + T('criado_em') + ", " + T('pago_em') + ", " + T('cancelada_em') + " FROM assinaturas " + w),
        ('jogador', "SELECT " + T('primeiro') + ", " + T('ultimo') + " FROM jogadores " + w),
        ('presenca', "SELECT nv, " + T('visto_em') + " FROM presenca " + w),
        ('progresso', "SELECT length(dados) AS tam, " + T('atualizado') + " FROM progresso " + w),
        ('presentes', "SELECT tipo, dias, " + T('ate') + ", " + T('em') + " FROM presentes " + w),
        ('bloqueio', "SELECT motivo, " + T('em') + " FROM bloqueios " + w)):
        add(str(i) + ' ' + t, q(sql)); time.sleep(3)
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
