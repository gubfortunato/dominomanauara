// 09/12 (dono: "verificar os números do adm se estão corretos"). Roda o código de verdade das telas da Área do dono (o
// servidor publicado, de main) só para LER: o banco é lido pela API do Cloudflare e toda escrita é ignorada (nunca chega
// ao banco); chamadas para fora que não sejam leitura (GET) também são barradas. O resultado vai para o arquivo
// criptografado. Uso: node adm_real.mjs <saída> <pasta do servidor de main>
import fs from 'node:fs';
import crypto from 'node:crypto';
const [, , OUT, SRV] = process.argv;
const ACC = process.env.CLOUDFLARE_ACCOUNT_ID, TOK = process.env.CLOUDFLARE_API_TOKEN, DBID = process.env.D1_ID;
const L = []; const w = (...a) => L.push(a.join(' '));
const ESCRITA = /\b(INSERT|UPDATE|DELETE|REPLACE|CREATE|DROP|ALTER|VACUUM|ATTACH|DETACH|REINDEX)\b/i;
const CHAVE = 'diag-' + crypto.randomBytes(12).toString('hex');
const HASH = crypto.createHash('sha256').update(CHAVE).digest('hex');
let lidas = 0; const ignoradas = {}, barradas = {};
const _fetch = globalThis.fetch;
const val = x => x === undefined ? null : typeof x === 'boolean' ? (x ? 1 : 0) : x;
async function d1(sql, params) {
  if (ESCRITA.test(sql)) { const k = sql.replace(/\s+/g, ' ').trim().slice(0, 60); ignoradas[k] = (ignoradas[k] || 0) + 1; return { results: [], meta: { changes: 0, last_row_id: 0 } }; }
  if (/FROM\s+dono_cofre/i.test(sql)) return { results: [{ hash: HASH, cofre: null }], meta: {} };
  lidas++;
  for (let t = 0; ; t++) {
    let j = {};
    try {
      const r = await _fetch(`https://api.cloudflare.com/client/v4/accounts/${ACC}/d1/database/${DBID}/query`, {
        method: 'POST', headers: { Authorization: 'Bearer ' + TOK, 'content-type': 'application/json' }, body: JSON.stringify({ sql, params: (params || []).map(val) }) });
      j = await r.json();
    } catch (e) { j = { errors: [String(e)] }; }
    if (j.success) return j.result[j.result.length - 1] || { results: [], meta: {} };
    if (t >= 2) throw new Error('D1: ' + JSON.stringify(j.errors || j).slice(0, 240));
    await new Promise(r => setTimeout(r, 1500));
  }
}
class Stmt {
  constructor(sql, p) { this.sql = sql; this.p = p || []; }
  bind(...p) { return new Stmt(this.sql, p); }
  async all() { const r = await d1(this.sql, this.p); return { results: r.results || [], meta: r.meta || {}, success: true }; }
  async run() { return this.all(); }
  async first(col) { const r = await d1(this.sql, this.p); const row = (r.results || [])[0]; if (!row) return null; return col ? row[col] : row; }
  async raw() { const r = await d1(this.sql, this.p); return (r.results || []).map(o => Object.values(o)); }
}
const DB = { prepare: sql => new Stmt(sql), batch: async ss => { const out = []; for (const s of ss) out.push(await s.all()); return out; }, exec: async sql => { await d1(sql, []); return { count: 0 }; } };
globalThis.fetch = async (u, o = {}) => {
  const url = typeof u === 'string' ? u : (u && u.url) || String(u), m = String(o.method || (u && u.method) || 'GET').toUpperCase();
  if (/asaas\.com/.test(url) && m === 'GET') return _fetch(u, o);   // só consulta no Asaas
  const k = m + ' ' + url.split('?')[0]; barradas[k] = (barradas[k] || 0) + 1;
  return new Response(JSON.stringify({ erro: 'barrado-no-diagnostico' }), { status: 503, headers: { 'content-type': 'application/json' } });
};
const env = {
  DB, ASAAS_API_KEY: process.env.ASAAS_API_KEY || '', VERSAO: 'diag',
  AI: { run: async () => ({}) },
  MESA: { idFromName: () => ({}), get: () => ({ fetch: async () => new Response('{}', { status: 503 }) }) },
};
const pend = [];
const ctx = { waitUntil: p => { pend.push(Promise.resolve(p).catch(() => {})); }, passThroughOnException() {} };
const worker = (await import(SRV + '/src/index.js')).default;
const rotas = ['/dono/numeros', '/dono/crescimento?dias=7', '/dono/crescimento?dias=30', '/dono/ritmo', '/dono/relatorio', '/dono/pagamentos',
  '/dono/assinaturas', '/dono/apoiadores', '/dono/quarta', '/dono/presenca', '/dono/nps', '/dono/crescimento?dias=60&novo=1', '/dono/parados', '/dono/burlas', '/dono/rede', '/dono/natal', '/dono/turmas', '/dono/robos', '/dono/robo', '/dono/patrocinadores', '/dono/avisos', '/dono/papo', '/dono/apelidos', '/dono/jogadores', '/dono/mesas', '/vivo/resumo'];
w('== Área do dono: o código de verdade, só leitura', new Date().toISOString());
for (const r of rotas) {
  const t0 = Date.now(), l0 = lidas;
  try {
    const res = await worker.fetch(new Request('https://api.gubfort.workers.dev' + r, { headers: { 'x-admin-key': CHAVE, origin: 'https://dominomanauara.com.br' } }), env, ctx);
    const tx = await res.text();
    w(`\n### ${r} (http ${res.status}, ${lidas - l0} consultas, ${Date.now() - t0} ms)`);
    w(tx.length > 400000 ? tx.slice(0, 400000) + ' …(cortado)' : tx);
  } catch (e) { w(`\n### ${r} ERRO`, String(e && e.stack || e).slice(0, 400)); }
}
await Promise.race([Promise.all(pend), new Promise(r => setTimeout(r, 20000))]);
w('\n== escritas ignoradas (não chegaram ao banco):', JSON.stringify(ignoradas));
w('== chamadas barradas:', JSON.stringify(barradas));
w('== consultas lidas:', lidas);
fs.appendFileSync(OUT, L.join('\n') + '\n');
process.exit(0);
