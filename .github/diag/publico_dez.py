# 21/12: como terminou o Desafio das Confrarias. Só SELECT. Sai criptografado.
import json, subprocess, sys, time
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
A = int(time.time() * 1000)
T = "datetime((%s - 14400000) / 1000, 'unixepoch')"
add('mensagem 209: aparelho', q("SELECT substr(aparelho, 1, 160) AS aparelho, versao, contato IS NOT NULL AS contato, status FROM mensagens WHERE id = 209"))
add('mensagens de perda de progresso, todo o período', q("SELECT id, substr(texto, 1, 220) AS texto, substr(aparelho, 1, 60) AS ap, versao, " + T % 'criado_em' + " AS em FROM mensagens WHERE texto LIKE '%reinici%' OR texto LIKE '%perdi %' OR texto LIKE '%do zero%' OR texto LIKE '%meu progresso%' OR texto LIKE '%sumiu%' OR texto LIKE '%zerou%' OR texto LIKE '%apagou%' OR texto LIKE '%criar%conta%' ORDER BY id DESC LIMIT 20"))
add('linga: partidas por dia no aparelho dela', q("SELECT dia, n FROM partidas_dia WHERE aparelho = (SELECT aparelho FROM jogadores_nome WHERE nome = 'Linga') ORDER BY dia"))
add('offline_uso do aparelho', q("SELECT dia, n FROM offline_uso WHERE aparelho = (SELECT aparelho FROM jogadores_nome WHERE nome = 'Linga')"))
open(OUT, 'a', encoding='utf-8').write('\n'.join(L) + '\n')
