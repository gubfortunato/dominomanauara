# 31/12 (dono: "overview do jogo desde o início" e "analise todos os dados do adm"), como em 29/12 (dono: "avaliação do crescimento de acordo com os dados do adm; revise se tudo está correto"). Só SELECT e GET; códigos viram resumo. Sai criptografado.
import json, subprocess, sys, time, os, re, hashlib, urllib.request, urllib.error, datetime
OUT = sys.argv[1]; D = os.environ['GITHUB_WORKSPACE'] + '/.github/diag'
wt = open('wrangler.toml').read(); idb = re.search(r'database_id\s*=\s*"([0-9a-f-]{30,})"', wt).group(1)
r = subprocess.run(['node', D + '/adm_real.mjs', '/tmp/adm.txt', '/tmp/m/servidor'], env=dict(os.environ, D1_ID=idb), capture_output=True, text=True, timeout=900)
L = []
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
add('adm', [open('/tmp/adm.txt').read() if os.path.exists('/tmp/adm.txt') else 'sem', r.stderr[-600:]])
def q(sql):
    assert re.match(r'\s*(SELECT|WITH)', sql)
    for k in range(3):
        r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
        try: return json.loads(r.stdout)[0]['results']
        except Exception: time.sleep(4)
    return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
h = lambda x: hashlib.sha256(('g31' + str(x)).encode()).hexdigest()[:12] if x else None
def raw(t, sql, cols=('aparelho', 'codigo', 'a')):
    l = q(sql)
    for x in l:
        for c in cols:
            if c in x: x[c] = ('teste-' if str(x[c]).startswith('teste-') else '') + str(h(x[c]))
    add(t, l)
raw('pedidos', "SELECT id, aparelho, produto, valor, status, criado_em, pago_em FROM pedidos WHERE status IN ('pago','devolvido') ORDER BY pago_em")
raw('abertos', "SELECT date((criado_em - 14400000)/1000,'unixepoch') AS dia, status, COUNT(*) AS n, COUNT(DISTINCT aparelho) AS ap FROM pedidos WHERE criado_em >= 1795752000000 GROUP BY dia, status")
raw('planos', "SELECT aparelho, codigo, ate, desde FROM planos")
raw('pagadores', "SELECT p.pedido AS id, p.pessoa AS a FROM pagadores p")
raw('cortesias', "SELECT aparelho FROM cortesias"); raw('dono', "SELECT aparelho FROM dono_aparelhos")
raw('presentes', "SELECT aparelho, ate, tirado FROM presentes_dono"); raw('natal', "SELECT aparelho, via, ate_antes, ate, em FROM natal_presente")
raw('assin', "SELECT pedido, aparelho, status, produto, valor, promo, pagos, criado_em, cancelada_em, reajustada FROM assinaturas")
raw('jog', "SELECT aparelho, primeiro, ultimo, jogou, semente, partidas, informou FROM jogadores")
raw('ah', "SELECT dia, COUNT(DISTINCT aparelho) AS n, SUM(CASE WHEN aparelho LIKE 'teste-%' THEN 1 ELSE 0 END) AS t FROM acessos_hora GROUP BY dia ORDER BY dia")
raw('ahap', "SELECT aparelho, group_concat(DISTINCT substr(dia, 6)) AS d FROM acessos_hora GROUP BY aparelho")
raw('vivo', "SELECT * FROM vivo_dia ORDER BY dia"); raw('pd', "SELECT dia, SUM(n) AS n, COUNT(DISTINCT aparelho) AS ap FROM partidas_dia GROUP BY dia ORDER BY dia")
raw('pico', "SELECT dia, MAX(maximo) AS m FROM pico_hora GROUP BY dia ORDER BY dia"); raw('mesas', "SELECT date((criado_em - 14400000)/1000,'unixepoch') AS dia, COUNT(*) AS n FROM mesas_criadas GROUP BY dia ORDER BY dia")
raw('rel', "SELECT dia, dados FROM relatorios ORDER BY dia DESC LIMIT 80")
raw('jh', "SELECT * FROM jogo_hora ORDER BY dia, hora")
raw('mdia', "SELECT * FROM mesas_dia ORDER BY dia, tipo")
raw('funil', "SELECT dia, passo, modo, n FROM funil_uso ORDER BY dia")
raw('patro', "SELECT p.nome, c.patro, c.dia, c.espaco, c.vistas, c.cliques FROM patro_contagem c LEFT JOIN patrocinadores p ON p.id = c.patro ORDER BY c.dia")
raw('avis', "SELECT (SELECT COUNT(*) FROM avisos) AS avisos, (SELECT COUNT(*) FROM avisos_id) AS ids, (SELECT COUNT(DISTINCT aparelho) FROM avisos_id) AS aparelhos, (SELECT COUNT(*) FROM turmas) AS turmas, (SELECT COUNT(*) FROM turma_membros) AS membros, (SELECT COUNT(*) FROM fotos) AS fotos, (SELECT COUNT(*) FROM bloqueios) AS bloqueios")
raw('usoh', "SELECT dia, COUNT(*) AS ap, SUM(partidas) AS partidas, SUM(publicas) AS publicas, SUM(mesas) AS mesas FROM limites GROUP BY dia ORDER BY dia")
raw('nps1', "SELECT * FROM nps LIMIT 1")
raw('convites', "SELECT COUNT(*) AS n FROM convites")
raw('novosdia', "SELECT date((primeiro - 14400000)/1000,'unixepoch') AS dia, semente, COUNT(*) AS n, SUM(jogou) AS j FROM jogadores WHERE aparelho NOT LIKE 'teste-%' GROUP BY dia, semente ORDER BY dia")
raw('calc', "SELECT periodo, COUNT(*) AS n, SUM(jogadas) AS j, SUM(pontos) AS p FROM calcada GROUP BY periodo")
raw('ultpg', "SELECT MAX(pago_em) AS u, COUNT(*) AS n, SUM(valor) AS v FROM pedidos WHERE status='pago'")
K = os.environ.get('ASAAS_API_KEY', ''); AS = 'https://api.asaas.com/v3'
def get(p):
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(AS + p, headers={'access_token': K, 'User-Agent': 'dominomanauara-servidor'}), timeout=40).read().decode())
    except Exception as e: return {'erro': str(e)[:100]}
pg, off = [], 0
while off < 4000:
    j = get(f'/payments?dateCreated%5Bge%5D=2026-10-20&limit=100&offset={off}'); d = j.get('data') or []
    if j.get('erro'): pg.append(j); break
    for x in d: pg.append({k: x.get(k) for k in ('id', 'status', 'value', 'netValue', 'billingType', 'dateCreated', 'paymentDate', 'confirmedDate', 'dueDate', 'checkoutSession', 'externalReference', 'deleted')} | {'sub': bool(x.get('subscription')), 'desc': (x.get('description') or '')[:40]})
    if not j.get('hasMore'): break
    off += 100
add('asaas', pg)
ck = q("SELECT id, checkout FROM pedidos WHERE status IN ('pago','devolvido')"); add('ck', ck)
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
