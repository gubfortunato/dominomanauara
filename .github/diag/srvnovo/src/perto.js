// 25/12 (dono: "vamos ver a questão da lentidão"): o banco (D1) fica no oeste dos Estados Unidos e não muda de lugar. O servidor roda
// perto do jogador (São Paulo, Rio, Manaus), e cada consulta ia e voltava (~190 ms): telas com 10 a 20 consultas levavam 2 a 5 s.
// As rotas desta lista passam por um Durable Object que roda perto do banco: o pedido viaja uma vez só e as consultas ficam ao lado.
// As mesas (WebSocket), os pagamentos e o que só faz uma consulta continuam como estavam. Se o atendimento de lá falhar, o pedido
// é atendido aqui mesmo, como antes, e a rota fica 1 minuto sem tentar de novo. Desligar tudo: PERTO_LIGADO = "0" no wrangler.template.toml.
const GET = new Set(['/plano', '/plano/irmao', '/uso', '/ranking', '/ranking/campeao', '/campeoes', '/turma', '/desafio', '/desafio/ranking', '/duelo',
  '/rede', '/rede/jogou', '/rede/jogador', '/rede/chamado', '/segunda/placar', '/intervalo/placar', '/quarta/placar', '/quinta/placar', '/sexta/placar', '/sabado/placar', '/hh/placar']);
// só pedidos que podem ser repetidos sem estrago (procurar mesa, conferir o limite, pedir ou aceitar amizade)
const POST = new Set(['/mesa/rapida', '/mesa/nova', '/offline', '/rede/pedir', '/rede/responder', '/rede/cartao']);
export const vaiPerto = (metodo, caminho) => metodo === 'GET' ? GET.has(caminho) || caminho.startsWith('/dono/') : metodo === 'POST' && POST.has(caminho);
export const QTOS = 2;   // 25/12: o terceiro nasceu em Dallas, longe do banco (San José)
const alvo = (env, i) => env.PERTO.get(env.PERTO.idFromName('perto-' + i), { locationHint: 'wnam' });
let pausaAte = 0;
export async function irPerto(req, url, env) {
  if (!env.PERTO || env.PERTO_LIGADO === '0' || !vaiPerto(req.method, url.pathname) || Date.now() < pausaAte) return { req };
  const corpo = req.method === 'POST' ? await req.arrayBuffer() : undefined;
  const monta = hd => new Request(req.url, { method: req.method, headers: hd, body: corpo });
  try {
    const hd = new Headers(req.headers); hd.set('x-ip-borda', req.headers.get('cf-connecting-ip') || ''); hd.delete('cf-connecting-ip');
    let tm; const espera = new Promise((_, nao) => { tm = setTimeout(() => nao(new Error('demorou')), 9000); });
    try { return { res: await Promise.race([alvo(env, Math.floor(Math.random() * QTOS)).fetch(monta(hd)), espera]) }; } finally { clearTimeout(tm); }
  } catch (e) {
    pausaAte = Date.now() + 60000;
    try { console.error('perto', url.pathname, String((e && e.message) || e).slice(0, 200)); } catch (x) {}
    return { req: corpo === undefined ? req : monta(new Headers(req.headers)) };   // atende aqui, como antes
  }
}
// O atendimento perto do banco: o mesmo código do servidor, com o endereço de rede que a borda viu
export function fazPerto(principal) {
  return class {
    constructor(ctx, env) { this.ctx = ctx; this.env = env; this.onde = ''; }
    async fetch(req) {
      const url = new URL(req.url);
      if (url.pathname === '/perto/medir') return Response.json(await this.medir());
      const hd = new Headers(req.headers), ip = hd.get('x-ip-borda'); hd.delete('x-ip-borda'); if (ip) hd.set('cf-connecting-ip', ip);
      const corpo = req.method === 'POST' ? await req.arrayBuffer() : undefined;
      return principal.fetch(new Request(req.url, { method: req.method, headers: hd, body: corpo }), this.env, { perto: true, waitUntil: p => this.ctx.waitUntil(Promise.resolve(p).catch(() => {})) });
    }
    async medir() {
      if (!this.onde) { try { this.onde = ((await (await fetch('https://cloudflare.com/cdn-cgi/trace')).text()).match(/colo=(\w+)/) || [])[1] || '?'; } catch (e) { this.onde = '?'; } }
      return { onde: this.onde, ms: await umaConsulta(this.env) };
    }
  };
}
export async function umaConsulta(env) { const v = []; for (let i = 0; i < 4; i++) { const t = Date.now(); await env.DB.prepare('SELECT 1 AS x').first(); v.push(Date.now() - t); } return v.sort((a, b) => a - b)[1]; }
// GET /saude/perto: onde roda cada um e quanto leva uma consulta de lá e daqui (nenhum dado de jogador)
export async function saudePerto(env) {
  const l = []; if (env.PERTO) for (let i = 0; i < QTOS; i++) { const t = Date.now(); try { const r = await (await alvo(env, i).fetch('https://perto/perto/medir')).json(); l.push(Object.assign(r, { ida: Date.now() - t })); } catch (e) { l.push({ erro: String((e && e.message) || e).slice(0, 80) }); } }
  return { ligado: !!env.PERTO && env.PERTO_LIGADO !== '0', perto: l, daqui: await umaConsulta(env) };
}
