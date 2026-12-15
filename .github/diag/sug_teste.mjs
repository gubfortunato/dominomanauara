// 15/12: teste das sugestões de resposta do NPS com as respostas de verdade e a IA de verdade. Só leitura (SELECT). Sai criptografado.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
const OUT = process.argv[2], DIAG = process.argv[3];
const ACC = process.env.CLOUDFLARE_ACCOUNT_ID, TOK = process.env.CLOUDFLARE_API_TOKEN;
const out = t => fs.appendFileSync(OUT, t + '\n');
const sqlv = v => v == null ? 'NULL' : typeof v === 'number' ? String(v) : `'${String(v).replace(/'/g, "''")}'`;
function q(sql) {
  if (!/^\s*SELECT/i.test(sql)) throw new Error('só SELECT');
  try { return JSON.parse(execFileSync('wrangler', ['d1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }))[0].results; }
  catch (e) { return []; }
}
const DB = { prepare(sql) { let a = []; const o = { bind(...x) { a = x; return o; }, async first() { let i = 0; return q(sql.replace(/\?/g, () => sqlv(a[i++])))[0] || null; }, async all() { let i = 0; return { results: q(sql.replace(/\?/g, () => sqlv(a[i++]))) }; }, async run() { throw new Error('escrita bloqueada no teste'); } }; return o; } };
const NOV = fs.readFileSync(DIAG + '/novidades40.json', 'utf8');
const f0 = globalThis.fetch;
globalThis.fetch = (u, o) => String(u).includes('dominomanauara.com.br/novidades.json') ? Promise.resolve(new Response(NOV)) : f0(u, o);
let LOG = [], FORMA = null;
async function aiRun(model, input) {
  const t = Date.now();
  // a IA de verdade, por um Worker de teste rodando no 'wrangler dev' (a ligação da IA vai para a Cloudflare; nada é publicado)
  const r = process.env.IA_URL ? await f0(process.env.IA_URL, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ model, input }) })
    : await f0(`https://api.cloudflare.com/client/v4/accounts/${ACC}/ai/run/${model}`, { method: 'POST', headers: { authorization: 'Bearer ' + TOK, 'content-type': 'application/json' }, body: JSON.stringify(input) });
  const j = await r.json().catch(() => ({}));
  if (!j.success) { LOG.push({ model, erro: JSON.stringify(j.errors || j).slice(0, 300), ms: Date.now() - t }); throw new Error('ia'); }
  if (!FORMA && model.includes('gpt-oss')) FORMA = JSON.stringify(j.result).slice(0, 600);
  LOG.push({ model, ms: Date.now() - t, uso: j.result && j.result.usage ? JSON.stringify(j.result.usage) : '' , r: j.result });
  return j.result;
}
const novo = await import('/tmp/m/servidor/src/gestor_novo.js');
const velho = await import('/tmp/m/servidor/src/gestor.js');
const envOss = { DB, AI: { run: aiRun } };
const envLlama = { DB, AI: { run: (m, i) => m.includes('gpt-oss') ? Promise.reject(new Error('x')) : aiRun(m, i) } };
const ROT = { p1por: 'Por que a nota', p4por: 'Por que a primeira partida foi difícil', p5por: 'Por que pareceu injusto', p9: 'O que mudaria primeiro', p11: 'Recado', p2o: 'Gosta (outro)', p3o: 'Incomoda (outro)', p7o: 'Viraria sócio (outro)', p8o: 'Vale no Sócio (outro)' };
const rows = q("SELECT chave, nota, socio, aparelho IS NOT NULL AS ap, q, criado, versao FROM nps WHERE status IS NULL OR status != 'teste' ORDER BY criado DESC");
const comTexto = rows.filter(r => { let x = {}; try { x = JSON.parse(r.q || '{}'); } catch (e) {} return Object.keys(ROT).some(k => x[k]); });
const baixas = rows.filter(r => r.nota <= 8 && !comTexto.includes(r));
const escolha = [...comTexto.filter(r => r.nota <= 8), ...comTexto.filter(r => r.nota > 8).slice(0, 14), ...baixas.slice(0, 3)].slice(0, Number(process.argv[4] || 24));
out(`== teste sugestões NPS: ${rows.length} respostas, ${comTexto.length} com texto, testando ${escolha.length}`);
for (const r of escolha) {
  let x = {}; try { x = JSON.parse(r.q || '{}'); } catch (e) {}
  out('\n############ ' + novo.npsTexto(r, x).replace(/\n/g, '\n# '));
  // como era (o pedido antigo, só os textos soltos, llama)
  try {
    const textos = Object.keys(ROT).filter(k => x[k]).map(k => ROT[k] + ': ' + x[k]).join('\n');
    const texto = `Resposta dele na pesquisa de satisfação do jogo (nota ${r.nota} de 0 a 10, quanto recomendaria o jogo):\n` + textos;
    const { sistema, usuario } = velho.promptRascunho(envLlama, r.socio ? 'É sócio.' : 'Não é sócio.', texto, 'pesquisa', x.p10 === 'sim' ? (x.p10nome || '') : '');
    LOG = []; const t = Date.now();
    const a = await envLlama.AI.run('@cf/meta/llama-3.3-70b-instruct-fp8-fast', { messages: [{ role: 'system', content: sistema }, { role: 'user', content: usuario }], max_tokens: 400, temperature: 0.3 });
    out(`-- ANTES (llama, 1 passada, ${Date.now() - t} ms):\n${novo.textoIA(a)}`);
  } catch (e) { out('-- ANTES: erro ' + JSON.stringify(LOG.slice(-1))); }
  for (const [nm, env] of [['NOVO gpt-oss', envOss], ['NOVO llama', envLlama]]) {
    LOG = []; const t = Date.now();
    let res; try { res = await novo.sugestaoDono(env, { chave: r.chave }); } catch (e) { res = { erro: String(e).slice(0, 200) }; }
    const ok = LOG.filter(l => !l.erro);
    out(`-- ${nm} (${Date.now() - t} ms; ${ok.map(l => l.model.split('/').pop() + ' ' + l.ms + 'ms ' + l.uso).join(' | ')}${LOG.some(l => l.erro) ? ' | erros: ' + LOG.filter(l => l.erro).map(l => l.model.split('/').pop() + ' ' + l.erro).join(' ; ') : ''})`);
    if (ok[0]) out(`   rascunho: ${novo.textoIA(ok[0].r).replace(/\n/g, ' ')}`);
    out(`   FINAL: ${res.texto || JSON.stringify(res)}`);
  }
}
out('\n== forma da resposta do gpt-oss: ' + FORMA);
