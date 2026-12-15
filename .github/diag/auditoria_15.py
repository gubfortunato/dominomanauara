# 15/12 (dono: "verifique essa auditoria"; lembrete de 03/12: tempo da vez): só SELECT, só totais. Sai criptografado.
import json, subprocess, sys
OUT = sys.argv[1]; L = []
def q(sql):
    r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], capture_output=True, text=True)
    try: return json.loads(r.stdout)[0]['results']
    except Exception: return [{'erro': (r.stderr or r.stdout or '')[-300:]}]
def add(t, v): L.append('== ' + t); L.append(json.dumps(v, ensure_ascii=False))
FORA = "aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)"
add('tempo_uso por dia', q("SELECT dia, k, n FROM tempo_uso WHERE dia >= '2026-12-03' ORDER BY dia, k"))
add('ritmo por dia (jogadas de gente na mesa online)', q(f"SELECT dia, SUM(jogadas) AS jogadas, COUNT(DISTINCT aparelho) AS aparelhos, ROUND(1.0 * SUM(soma_ms) / SUM(jogadas) / 1000, 2) AS media_s FROM ritmo WHERE {FORA} AND dia >= '2026-12-03' GROUP BY dia ORDER BY dia"))
add('nps total', q("SELECT COUNT(*) AS n, SUM(classe = 'promotor') AS prom, SUM(classe = 'neutro') AS neu, SUM(classe = 'detrator') AS det, ROUND(AVG(nota), 2) AS media, SUM(status = 'teste') AS testes, MIN(criado) AS de, MAX(criado) AS ate FROM nps"))
add('nps sem testes por gatilho', q("SELECT gatilho, COUNT(*) AS n, SUM(classe = 'promotor') AS prom, SUM(classe = 'neutro') AS neu, SUM(classe = 'detrator') AS det, ROUND(AVG(nota), 2) AS media FROM nps WHERE status IS NULL OR status != 'teste' GROUP BY gatilho"))
add('nps sem testes por versao', q("SELECT versao, COUNT(*) AS n, SUM(classe = 'detrator') AS det, SUM(classe = 'promotor') AS prom FROM nps WHERE status IS NULL OR status != 'teste' GROUP BY versao ORDER BY versao"))
add('nps sem testes por socio', q("SELECT socio, COUNT(*) AS n, SUM(classe = 'promotor') AS prom, SUM(classe = 'detrator') AS det FROM nps WHERE status IS NULL OR status != 'teste' GROUP BY socio"))
add('nps notas 0 a 8 (sem testes)', q("SELECT criado, nota, classe, versao, socio, gatilho, completo, status, (q IS NOT NULL AND length(q) > 2) AS escreveu FROM nps WHERE (status IS NULL OR status != 'teste') AND nota <= 8 ORDER BY criado"))
add('nps perguntas mostradas por gatilho', q("SELECT gatilho, SUM(n) AS n FROM nps_visto GROUP BY gatilho"))
open(OUT, 'a').write('\n'.join(L) + '\n')
