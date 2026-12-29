# 29/12: teste das respostas do suporte com a IA (nada e publicado; só SELECT). Sai criptografado
import subprocess, sys, os, time, shutil
OUT = sys.argv[1]; D = os.environ['GITHUB_WORKSPACE'] + '/.github/diag'
shutil.copy(D + '/atende_novo.js', '/tmp/m/servidor/src/atende.js')
os.makedirs('/tmp/ia', exist_ok=True)
open('/tmp/ia/wrangler.toml', 'w').write('name = "dm-teste-ia"\nmain = "w.js"\ncompatibility_date = "2025-01-01"\n[ai]\nbinding = "AI"\n')
open('/tmp/ia/w.js', 'w').write('export default { async fetch(req, env) { const { model, input } = await req.json(); try { return Response.json({ success: true, result: await env.AI.run(model, input) }); } catch (e) { return Response.json({ success: false, errors: [String(e && e.message || e).slice(0, 300)] }); } } };\n')
p = subprocess.Popen(['wrangler', 'dev', '--port', '8799'], cwd='/tmp/ia', stdout=open('/tmp/ia.log', 'w'), stderr=subprocess.STDOUT)
for i in range(60):
    if subprocess.run(['curl', '-s', '-o', '/dev/null', '-X', 'POST', 'localhost:8799', '-d', '{}']).returncode == 0: break
    time.sleep(2)
r = subprocess.run(['node', D + '/ia29.mjs', OUT, '@cf/deepseek-ai/deepseek-v4.1-flash-1214', '220,216,213,214,211,207,206,204,201,196,195,187,188,186,185,184,171,170,208'], env=dict(os.environ, IA_URL='http://localhost:8799'), capture_output=True, text=True, timeout=900)
open(OUT, 'a', encoding='utf-8').write('\n== fim ' + r.stderr[-500:] + open('/tmp/ia.log').read()[-300:].replace('\n', ' ') + '\n')
p.terminate()
# rodada 1798563763
