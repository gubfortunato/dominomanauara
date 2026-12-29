// 29/12: teste das respostas novas do suporte com mensagens de verdade (só SELECT) e a IA de verdade (wrangler dev). Sai criptografado.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
const OUT = process.argv[2], MOD = (process.argv[3] || '').split(',').filter(Boolean), IDS = (process.argv[4] || '').split(',').map(Number);
const out = t => fs.appendFileSync(OUT, t + '\n');
const q = sql => { if (!/^\s*SELECT/i.test(sql)) throw new Error('só SELECT'); try { return JSON.parse(execFileSync('wrangler', ['d1', 'execute', 'dominomanauara', '--remote', '--json', '--command', sql], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }))[0].results; } catch (e) { return []; } };
const M = await import('/tmp/m/servidor/src/atende.js');
const SOC = 'É SÓCIO neste aparelho até 20/01 (1 mês, sem renovar).\nÚltimo pedido de pagamento neste aparelho: pago em 20/12.', NAO = 'NÃO tem plano neste aparelho.\nNenhum pedido de pagamento neste aparelho.';
const OUTRO = NAO + '\nACHADO: existe um plano valendo até 30/03, pago em 28/12, em OUTRO aparelho, com este mesmo apelido. O mais provável é que seja a mesma pessoa: pagou lá e agora abriu o jogo em outro lugar.\nAPARELHO NOVO: o jogo foi aberto nele pela primeira vez em 29/12, com 0 partidas.';
const CTX = { 224: OUTRO, 221: OUTRO, 201: OUTRO, 183: OUTRO, 217: 'É SÓCIO neste aparelho até 26/01 (1 mês, sem renovar).\nJoga neste aparelho desde 10/11, com 446 partidas.', 209: NAO + '\nAPARELHO NOVO: o jogo foi aberto nele pela primeira vez em 21/12, com 0 partidas.', 203: 'É SÓCIO neste aparelho até 19/12 (1 mês, sem renovar).\nÚltimo pedido de pagamento neste aparelho: não foi pago (aberto em 15/12).', 163: NAO, 171: NAO, 188: 'ESTÁ BLOQUEADO.\n' + NAO, 220: SOC + '\nCONVERSA DE ANTES:\nPessoa (26/12): Não ficou legal essa nova forma das frases. Melhor a antiga.\nResposta nossa (27/12): Obrigado por falar com a gente. A ideia da linha é mandar a frase sem cobrir a mesa nem as suas pedras. Me conta o que te incomodou: o dedo esbarra nela, ocupa espaço, ou ficou difícil achar a frase?' };
let LOG = [];
const env = { AI: { async run(model, input) { const t = Date.now(); const r = await fetch(process.env.IA_URL, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ model, input }) }); const j = await r.json().catch(() => ({})); if (!j.success) { LOG.push(model.split('/').pop() + ' ERRO ' + JSON.stringify(j.errors || j).slice(0, 200)); throw new Error('ia'); } const u = (j.result && j.result.usage) || {}; LOG.push(`${model.split('/').pop()} ${Date.now() - t}ms ${u.prompt_tokens || '?'}+${u.completion_tokens || '?'} ${u.neurons ? Math.round(u.neurons) + 'n' : ''}`); return j.result; } } };
let nov = []; try { const j = await (await fetch('https://dominomanauara.com.br/novidades.json')).json(); for (const n of j.versoes || []) for (const i of n.itens || []) if (nov.length < 40) nov.push(String(i).slice(0, 240)); } catch (e) {}
const rows = q(`SELECT id, tipo, texto, nome FROM mensagens WHERE id IN (${IDS.join(',')}) ORDER BY id DESC`);
for (const r of rows) {
  out(`\n#### ${r.id} [${r.tipo}] ${r.texto}`);
  for (const m of MOD) { LOG = []; const s = await M.sugerir(env, { id: r.id, aparelho: 'x', texto: r.texto, tipo: r.tipo, nome: r.nome, novidades: nov, ctx: CTX[r.id] || SOC, modelos: [m] }); out(`-- ${m.split('/').pop()}${s.modelo === 'pronta' ? ' (PRONTA)' : ''}${s.refez ? ' (refez)' : ''} [${LOG.join(' | ')}]\n${s.saida || 'SEM RESPOSTA'}`); if (s.modelo === 'pronta') break; }
}
