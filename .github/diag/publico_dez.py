# ensaio: confere que a consulta ao banco esta funcionando (1 numero, nada pessoal)
import json, subprocess, sys
r = subprocess.run(['wrangler', 'd1', 'execute', 'dominomanauara', '--remote', '--json', '--command', "SELECT COUNT(*) AS planos FROM planos"], capture_output=True, text=True)
open(sys.argv[1], 'a').write('PING ' + json.dumps(json.loads(r.stdout)[0]['results']) + '\n')
# rodada 1798899112
