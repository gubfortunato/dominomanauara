# 15/12 (dono: "auditoria de segurança: brechas, ataques, exposição de dados"). Só SELECT no banco e só leitura (GET/consulta)
# na API de números do Cloudflare. Só totais: nenhum nome, código, aparelho, endereço ou chave sai. Sai criptografado.
import json, subprocess, sys, os, urllib.request, datetime
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
DIA = 86400000
add('1 senha do dono trocada pela Área do administrador? (só a data, nunca o resumo)', q("SELECT COUNT(*) AS linhas, MAX(trocado_em) AS trocado_em FROM dono_cofre"))
add('2 avisos (notificações): total e servidores de envio (só o nome do servidor)', q("""SELECT substr(endpoint, 9, instr(substr(endpoint, 9), '/') - 1) AS servidor, COUNT(*) AS n,
  SUM(criado_em > (strftime('%s','now') * 1000 - 7 * 86400000)) AS ultimos7 FROM avisos GROUP BY servidor ORDER BY n DESC LIMIT 20"""))
add('3 avisos com o mesmo aparelho em muitas inscrições (quantos aparelhos têm 5+)', q("SELECT COUNT(*) AS aparelhos_5mais, MAX(n) AS maior FROM (SELECT aparelho, COUNT(*) AS n FROM avisos_id GROUP BY aparelho HAVING n >= 5)"))
add('4 NPS por dia e o maior número no mesmo minuto (sinal de robô)', q("""SELECT date(criado / 1000 - 4 * 3600, 'unixepoch') AS dia, COUNT(*) AS n,
  (SELECT MAX(c) FROM (SELECT COUNT(*) AS c FROM nps n2 WHERE date(n2.criado / 1000 - 4 * 3600, 'unixepoch') = date(n1.criado / 1000 - 4 * 3600, 'unixepoch') GROUP BY n2.criado / 60000)) AS max_minuto
  FROM nps n1 WHERE criado > strftime('%s','now') * 1000 - 14 * 86400000 GROUP BY dia ORDER BY dia"""))
add('5 tentativas barradas ou contadas por tipo, últimos 7 dias (trazer = código de sócio, irmao = plano achado)', q("""SELECT tipo, COUNT(*) AS n, COUNT(DISTINCT marca) AS redes,
  MAX(c) AS maior_por_rede FROM (SELECT tipo, marca, COUNT(*) AS c FROM tentativas WHERE criado_em > strftime('%s','now') * 1000 - 7 * 86400000 GROUP BY tipo, marca) GROUP BY tipo ORDER BY n DESC"""))
add('6 números de mesa errados nas últimas 2 horas (quem testa número por número)', q("SELECT COUNT(*) AS n, COUNT(DISTINCT marca) AS redes FROM codigos_errados"))
add('7 tamanho das tabelas que qualquer um escreve sem conta (linhas)', q("""SELECT (SELECT COUNT(*) FROM presenca) AS presenca, (SELECT COUNT(*) FROM avisos) AS avisos, (SELECT COUNT(*) FROM nps) AS nps,
  (SELECT COUNT(*) FROM perfil_sexo) AS perfil_sexo, (SELECT COUNT(*) FROM mensagens) AS mensagens, (SELECT COUNT(*) FROM tentativas) AS tentativas, (SELECT COUNT(*) FROM aparelhos) AS aparelhos"""))
add('8 aparelhos novos por dia (14 dias)', q("SELECT date(desde / 1000 - 4 * 3600, 'unixepoch') AS dia, COUNT(*) AS n FROM aparelhos WHERE desde > strftime('%s','now') * 1000 - 14 * 86400000 GROUP BY dia ORDER BY dia"))
# 9: pedidos de uso do Worker e do banco por dia, pela API de números do Cloudflare (só leitura). Sem permissão, sai o erro.
try:
    acc = os.environ.get('CLOUDFLARE_ACCOUNT_ID', ''); tok = os.environ.get('CLOUDFLARE_API_TOKEN', '')
    ate = datetime.datetime.utcnow().date(); de = ate - datetime.timedelta(days=13)
    gq = {'query': """query($a: String!, $de: Date!, $ate: Date!) { viewer { accounts(filter: {accountTag: $a}) {
      w: workersInvocationsAdaptive(limit: 2000, filter: {date_geq: $de, date_leq: $ate}) { sum { requests errors subrequests } dimensions { date scriptName } }
      d: d1AnalyticsAdaptiveGroups(limit: 2000, filter: {date_geq: $de, date_leq: $ate}) { sum { readQueries writeQueries rowsRead rowsWritten } dimensions { date } }
      o: durableObjectsInvocationsAdaptiveGroups(limit: 2000, filter: {date_geq: $de, date_leq: $ate}) { sum { requests } dimensions { date } } } } }""",
      'variables': {'a': acc, 'de': str(de), 'ate': str(ate)}}
    req = urllib.request.Request('https://api.cloudflare.com/client/v4/graphql', data=json.dumps(gq).encode(), headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    j = json.loads(urllib.request.urlopen(req, timeout=30).read())
    if j.get('errors'): add('9 uso do Cloudflare: erro', [e.get('message', '')[:200] for e in j['errors']][:4])
    a = (((j.get('data') or {}).get('viewer') or {}).get('accounts') or [{}])[0]
    w = {}
    for x in a.get('w') or []:
        k = x['dimensions']['date']; w.setdefault(k, {'req': 0, 'erros': 0}); w[k]['req'] += x['sum']['requests']; w[k]['erros'] += x['sum']['errors']
    add('9a Worker: pedidos por dia (limite do plano grátis: 100.000)', sorted(w.items()))
    add('9b banco D1 por dia (limite do plano grátis: 100.000 linhas escritas e 5 milhões lidas)', sorted([(x['dimensions']['date'], x['sum']) for x in a.get('d') or []]))
    add('9c Durable Objects (mesas) por dia', sorted([(x['dimensions']['date'], x['sum']['requests']) for x in a.get('o') or []]))
except Exception as e:
    add('9 uso do Cloudflare: falhou', str(e)[:300])
open(OUT, 'a').write('\n'.join(L) + '\n')
