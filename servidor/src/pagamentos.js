// Pagamentos pelo Asaas (Pix ou cartão): Plano Apoiador (30 dias ou 1 ano, sem renovação automática) e doações.
// Doação de R$ 20 leva 30 dias de plano de presente. Quem doa ganha selo ♥ (♥♥ a partir de R$ 30, ♥♥♥ a partir de R$ 100)
// e um código para levar plano e doações para outro celular.
// O Asaas avisa o pagamento pelo webhook (CHECKOUT_PAID); só então o plano liga. O jogo nunca vê CPF nem cartão:
// quem paga preenche tudo na página do Asaas. Aqui fica só o código do aparelho, o produto, o valor e as datas.
import { levarRede } from './rede.js';   // 23/12
import { promoValendo, promoAte, salRede, nomeChave, CHAVE_SQL } from './planos.js';
import { parecidos, avisarDono } from './pessoa.js';   // 01/12
import { motivoBloqueio, liberarQuemPagou } from './bloqueio.js';   // 11/11
import { casaAoLigar, casaDe, premiosDe, campeaoAte } from './copa.js';
import { enviarPush } from './webpush.js';
import { presenteDe, ateNaTroca, levarPresente, PRESENTE_SQL } from './natal.js';   // 21/12: presente de fim de ano
import { caminhoDe, caminhoTeste } from './caminho.js';   // 31/12: os 6 dias do sócio novo
import { contaTeste } from './contateste.js';
import { amigoPago, amigoNovidade, amigoDesfaz, amigoLevar } from './amigo.js';   // 31/12: Traga um amigo
import { registrarPagador, grupos, apelidosParecidos, esquecerGrupos } from './pessoas.js';   // 22/12: quem pagou (por pessoa, não por código)
import { contarSocios, jaPagaram } from './socios.js';   // 08/12: a conta única de sócios   // 17/11: aviso do presente do dono   // 10/11: tempo de casa e Copa dos Sócios
const DIA = 86400000;
export const PRODUTOS = {
  // 3.22: um jeito só de apoiar. Cada valor compra tempo de Apoiador (foto na mesa, selo ★, avatares exclusivos e o
  // Personalizar liberado) e soma para o selo ♥, que fica para sempre. Quanto mais, mais tempo e mais barato o mês.
  // 3.37.2: nome e descrição curtos e sem símbolos (com 45 letras no nome e 162 na descrição, o Asaas recusava a cobrança;
  // os que funcionaram tinham até 25 e 133). O teste da publicação abre e cancela uma cobrança de cada um da lista A_VENDA.
  // 3.37.2 (valores do dono): R$ 9,90 = 1 mês, R$ 19,90 = 3 meses, R$ 29,90 = 6 meses e "Quer dar mais?", um valor livre
  // de R$ 30 a R$ 500 em que cada R$ 5 vale 1 mês de Apoiador (R$ 60 = 1 ano). O servidor recusa valor fora da faixa.
  // 28/10 (planos, valores e nome do dono): só o Sócio da Calçada (antes Apoiador), em 1 mês, 3 meses ou 1 ano (R$ 9,90, R$ 24,90 e R$ 79,90), pago uma vez,
  // sem renovação automática. Além do que já tinha, o Apoiador cria mesas e joga partidas sem limite nas mesas com os
  // amigos e escreve no papo de mesa. Os de antes (abaixo) continuam valendo para os pedidos já feitos.
  // 28/10 (regras e preços do dono): mensal, trimestral e anual renovam sozinhos no cartão (assinatura do Asaas; cancela
  // quando quiser pelo app e o tempo pago vale até o fim). O "1 mês" avulso (Pix ou cartão, sem renovar) fica para quem
  // prefere o Pix. Preço normal em valor; na promoção de lançamento (até 05/11, 00:00 de Brasília), quem assina paga
  // promo.valor nas primeiras promo.vezes cobranças (mensal: 3 meses a R$ 9,90; trimestral: o 1º trimestre a R$ 24,90;
  // anual: o 1º ano a R$ 74,90) e depois o normal (o servidor muda o valor da assinatura no Asaas).
  // 24/11 (dono): o normal passou a R$ 12,90 por mês, R$ 27,90 a cada 3 meses e R$ 84,90 por ano (eram 14,90, 37,90 e 99,90)
  apm: { nome: 'Dominó Manauara - mensal', desc: 'Sócio da Calçada todo mês: partidas sem limite, papo de mesa, ranking completo, estatísticas, foto, selo e avatares.', valor: 12.90, dias: 31, recorrente: 'MONTHLY', promo: { valor: 9.90, vezes: 3 } },
  ap3: { nome: 'Dominó Manauara - 3 meses', desc: 'Sócio da Calçada trimestral: partidas sem limite, papo de mesa, ranking completo, estatísticas, foto, selo e avatares.', valor: 27.90, dias: 92, recorrente: 'QUARTERLY', promo: { valor: 24.90, vezes: 1 } },
  ap12: { nome: 'Dominó Manauara - 1 ano', desc: 'Sócio da Calçada anual: partidas sem limite, papo de mesa, ranking completo, estatísticas, foto, selo e avatares.', valor: 84.90, dias: 366, recorrente: 'YEARLY', promo: { valor: 74.90, vezes: 1 } },
  ap1: { nome: 'Dominó Manauara - 1 mês', desc: 'Sócio da Calçada por 1 mês: partidas sem limite, papo de mesa, ranking completo, estatísticas, foto, selo e avatares.', valor: 12.90, dias: 31, promo: { valor: 9.90, vezes: 1 } },
  // 04/11 (pedido do dono): 3 meses e 1 ano avulsos (Pix ou cartão, sem renovar), para quem não tem cartão
  ap3u: { nome: 'Dominó Manauara - 3 meses', desc: 'Sócio da Calçada por 3 meses: partidas sem limite, papo de mesa, ranking completo, estatísticas, foto, selo e avatares.', valor: 27.90, dias: 92, promo: { valor: 24.90, vezes: 1 } },
  ap12u: { nome: 'Dominó Manauara - 1 ano', desc: 'Sócio da Calçada por 1 ano: partidas sem limite, papo de mesa, ranking completo, estatísticas, foto, selo e avatares.', valor: 84.90, dias: 366, promo: { valor: 74.90, vezes: 1 } },
  // 12/11 (pedido do dono): Passe da semana, 7 dias de sócio, pago uma vez (Pix ou cartão), sem renovar. Para quem bate o
  // limite e quer jogar mais sem assinar. R$ 5,90 (dono). O Asaas não aceita cobrança abaixo de R$ 5,00 (testado em 12/11: R$ 4,90 recusado).
  aps: { nome: 'Dominó Manauara - 7 dias', desc: 'Passe da semana: 7 dias de Sócio da Calçada, com partidas sem limite, todas as mesas, papo de mesa e ranking completo.', valor: 5.90, dias: 7 },
  // 01/12 (pedido do dono): Passe quinzenal, 15 dias por R$ 7,90, pago uma vez (Pix ou cartão), sem renovar
  apq: { nome: 'Dominó Manauara - 15 dias', desc: 'Passe quinzenal: 15 dias de Sócio da Calçada, com partidas sem limite, todas as mesas, papo de mesa e ranking completo.', valor: 7.90, dias: 15 },
  apoio990: { nome: 'Dominó Manauara - 1 mês', desc: 'Sócio da Calçada do Dominó Manauara por 1 mês: foto na mesa online, selo e avatares exclusivos.', valor: 9.90, dias: 31 },
  apoio1990: { nome: 'Dominó Manauara - 3 meses', desc: 'Sócio da Calçada do Dominó Manauara por 3 meses: foto na mesa online, selo e avatares exclusivos.', valor: 19.90, dias: 92 },
  apoio2990: { nome: 'Dominó Manauara - 6 meses', desc: 'Sócio da Calçada do Dominó Manauara por 6 meses: foto na mesa online, selo e avatares exclusivos.', valor: 29.90, dias: 183 },
  livre: { nome: 'Dominó Manauara - sócio', livre: true },
  // até a 3.37.1 (continuam valendo para os pedidos já feitos e para algum celular que ainda não atualizou)
  apoio5: { nome: 'Dominó Manauara - 1 mês', desc: 'Sócio da Calçada do Dominó Manauara por 1 mês: foto na mesa online, selo e avatares exclusivos.', valor: 5, dias: 31 },
  apoio12: { nome: 'Dominó Manauara - 3 meses', desc: 'Sócio da Calçada do Dominó Manauara por 3 meses: foto na mesa online, selo e avatares exclusivos.', valor: 12, dias: 92 },
  apoio40: { nome: 'Dominó Manauara - 1 ano', desc: 'Sócio da Calçada do Dominó Manauara por 1 ano: foto na mesa online, selo e avatares exclusivos.', valor: 40, dias: 366 },
  // antigos (até a 3.21): continuam valendo para os pedidos já feitos e para algum celular que ainda não atualizou
  mensal: { nome: 'Sócio da Calçada · 30 dias', desc: 'Dominó Manauara: sua foto na mesa online, selo de sócio, avatares exclusivos e tudo do Personalizar liberado na hora, por 30 dias.', valor: 4.90, dias: 31 },
  anual: { nome: 'Sócio da Calçada · 1 ano', desc: 'Dominó Manauara: sua foto na mesa online, selo de sócio, avatares exclusivos e tudo do Personalizar liberado na hora, por 1 ano.', valor: 39.90, dias: 366 },
  doacao5: { nome: 'Doação ao Dominó Manauara', desc: 'Obrigado por ajudar a manter viva a tradição do dominó.', valor: 5 },
  doacao10: { nome: 'Doação ao Dominó Manauara', desc: 'Obrigado por ajudar a manter viva a tradição do dominó.', valor: 10 },
  doacao20: { nome: 'Doação ao Dominó Manauara', desc: 'Obrigado por ajudar a manter viva a tradição do dominó. Quem doa pode mostrar a foto na mesa online. De presente: 30 dias de Plano Apoiador.', valor: 20, brinde: 31 }
};
// Os botões que estão no app agora (o teste da publicação abre uma cobrança de cada)
export const A_VENDA = ['apm', 'ap3', 'ap12', 'ap1', 'ap3u', 'ap12u', 'aps', 'apq'];   // 01/12: passe quinzenal   // 28/10: mensal, trimestral e anual (renovam no cartão) e 1 mês avulso; 04/11: 3 meses e 1 ano avulsos; 12/11: passe da semana
// O preço de agora (na promoção de lançamento, o promocional)
export const emPromo = (prod, env, agora) => !!(prod && prod.promo && promoValendo(env, agora));
export const precoDe = (prod, env, agora) => emPromo(prod, env, agora) ? prod.promo.valor : prod.valor;
// GET /precos -> os preços de agora (o app mostra estes; sem internet, usa os dele)
// 01/12 (dono): quem entrou na promoção paga o "1 mês" a R$ 9,90 até completar 3 meses nesse preço (contando o mensal no cartão)
export const PROMO_MESES = 3;
export async function promoPessoal(env, aparelho) {
  const pr = PRODUTOS.ap1; if (!idOk(aparelho) || !pr || !pr.promo || emPromo(pr, env)) return null;
  try {
    const r = await env.DB.prepare("SELECT COUNT(*) AS n, MIN(criado_em) AS desde FROM pedidos WHERE aparelho = ? AND status = 'pago' AND produto IN ('ap1', 'apm') AND ABS(valor - ?) < 0.005").bind(aparelho, pr.promo.valor).first();
    if (!r || !r.n || !(r.desde < promoAte(env)) || r.n >= PROMO_MESES) return null;
    return { valor: pr.promo.valor, usados: r.n, de: PROMO_MESES };
  } catch (e) { return null; }
}
export async function precos(env, origin, h, url) {
  const itens = {};
  for (const k of A_VENDA) { const p = PRODUTOS[k], pr = emPromo(p, env); itens[k] = { valor: precoDe(p, env), normal: p.valor, vezes: pr ? p.promo.vezes : 0, ciclo: p.recorrente || null }; }
  const pp = url ? await promoPessoal(env, url.searchParams.get('aparelho')) : null;   // 01/12: o preço da promoção de quem entrou nela
  if (pp && itens.ap1) itens.ap1 = Object.assign({}, itens.ap1, { valor: pp.valor, pessoal: { usados: pp.usados, de: pp.de } });
  return h.json({ promoAte: promoAte(env), promo: promoValendo(env), itens, agora: Date.now() }, 200, origin);
}
// Valor livre: de R$ 30 a R$ 500; cada R$ 5 vale 1 mês (R$ 60 = 12 meses = 1 ano)
export const LIVRE = { min: 30, max: 500, porMes: 5 };
export function valorLivre(v) {
  const n = typeof v === 'number' ? v : Number(String(v == null ? '' : v).replace(',', '.'));
  if (!Number.isFinite(n)) return null;
  const c = Math.round(n * 100);
  if (Math.abs(c - n * 100) > 1e-6 || c < LIVRE.min * 100 || c > LIVRE.max * 100) return null;
  return c / 100;
}
export const mesesDoValor = v => Math.floor((v + 1e-9) / LIVRE.porMes);
export const diasDosMeses = m => Math.ceil(m * 30.5);   // 1 = 31, 3 = 92, 6 = 183, 12 = 366
function textoMeses(m) { const a = Math.floor(m / 12), r = m % 12; return [a ? `${a} ${a === 1 ? 'ano' : 'anos'}` : '', r ? `${r} ${r === 1 ? 'mês' : 'meses'}` : ''].filter(Boolean).join(' e '); }
// o produto de um pedido (no valor livre, o tempo sai do valor pago)
export function produtoDoPedido(produto, valor) {
  const p = PRODUTOS[produto];
  if (!p) return null;
  if (!p.livre) return p;
  const meses = mesesDoValor(Number(valor) || 0);
  return Object.assign({}, p, { valor: Number(valor), dias: diasDosMeses(meses), desc: `Sócio da Calçada por ${textoMeses(meses)}: partidas sem limite, papo de mesa, ranking completo, estatísticas, foto, selo e avatares.` });
}
const PEDIDOS_POR_HORA = 12, TROCAS_POR_HORA = 10;
const idOk = v => /^[a-z0-9-]{8,40}$/i.test(String(v || ''));
const hex = n => [...crypto.getRandomValues(new Uint8Array(n))].map(b => b.toString(16).padStart(2, '0')).join('');
// Código para levar o plano para outro celular: 8 letras/números sem os que confundem (0/O, 1/I).
export function novoCodigo() {
  const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', b = crypto.getRandomValues(new Uint8Array(8));
  return [...b].map(x => A[x % A.length]).join('');
}
function base(env) { return /_hmlg_/.test(env.ASAAS_API_KEY || '') ? 'https://api-sandbox.asaas.com/v3' : 'https://api.asaas.com/v3'; }
async function asaas(env, path, metodo, corpo) {
  const r = await fetch(base(env) + path, {
    method: metodo || 'GET',
    headers: { 'access_token': env.ASAAS_API_KEY, 'content-type': 'application/json', 'User-Agent': 'dominomanauara-servidor' },
    body: corpo ? JSON.stringify(corpo) : undefined
  });
  return { status: r.status, j: await r.json().catch(() => ({})) };
}
const mudou = res => (res && res.meta && res.meta.changes != null ? res.meta.changes : res && res.changes) || 0;

async function planoDe(env, aparelho) {
  return await env.DB.prepare('SELECT ate, codigo FROM planos WHERE aparelho = ?').bind(aparelho).first();
}
// A "conta de apoio" do aparelho é a linha em planos (ate = 0 quando só doou): é ela que tem o código para trocar de celular.
async function novaConta(env, aparelho, ate) {
  for (let k = 0; k < 5; k++) {
    try { await env.DB.prepare('INSERT INTO planos (aparelho, ate, desde, codigo) VALUES (?, ?, ?, ?)').bind(aparelho, ate, Date.now(), novoCodigo()).run(); return; }
    catch (e) { if (k === 4) throw e; }   // código repetido (raríssimo): tenta outro
  }
}
export async function ligarPlano(env, aparelho, dias) {
  const agora = Date.now(), p = await planoDe(env, aparelho);
  const ate = Math.max(agora, (p && p.ate) || 0) + dias * DIA;
  if (p) await env.DB.prepare('UPDATE planos SET ate = ? WHERE aparelho = ?').bind(ate, aparelho).run();
  else await novaConta(env, aparelho, ate);
  // 21/12: primeira compra de quem estava no presente de fim de ano: é sócio desde hoje (e não desde o presente)
  try {
    const g = p && await presenteDe(env, aparelho);
    if (g && g.via !== 'passe' && p.ate === g.ate && !(await env.DB.prepare("SELECT 1 AS x FROM pedidos WHERE aparelho = ? AND status = 'pago' AND pago_em < ?").bind(aparelho, g.em).first())) await env.DB.prepare('UPDATE planos SET desde = ? WHERE aparelho = ?').bind(agora, aparelho).run();
  } catch (e) {}
  await casaAoLigar(env, aparelho, p && p.ate, agora);   // 10/11: tempo de casa (zera se ficou mais de 7 dias vencido)
  await liberarQuemPagou(env, aparelho);   // 11/11: bloqueado por burlar o limite grátis que vira sócio: desbloqueado
  return ate;
}
// data para o Asaas, no horário de Brasília (UTC-3): "AAAA-MM-DD HH:MM:SS"
const dataAsaas = t => new Date(t - 3 * 3600000).toISOString().replace('T', ' ').slice(0, 19);
const diaBRde = t => new Date(t - 3 * 3600000).toISOString().slice(0, 10);
async function garantirConta(env, aparelho) { if (!(await planoDe(env, aparelho))) await novaConta(env, aparelho, 0); }

// Selo ♥: soma de todos os apoios pagos (desde a 3.22 qualquer pagamento conta; antes, só as doações), desde quando e o último
export const nivelDoador = t => t >= 100 ? 3 : t >= 30 ? 2 : t > 0 ? 1 : 0;
// 3.25: cortesia do dono (o aparelho do administrador): selo de doador e tempo de Apoiador sem pagamento — não entra
// em nenhuma soma de dinheiro nem na contagem de planos do painel.
export async function cortesiaDe(env, aparelho) {
  try { return await env.DB.prepare('SELECT nivel, desde FROM cortesias WHERE aparelho = ?').bind(aparelho).first(); } catch (e) { return null; }
}
export async function doadorDe(env, aparelho) {
  const r = await env.DB.prepare("SELECT COUNT(*) AS n, COALESCE(SUM(valor), 0) AS total, MAX(pago_em) AS ultima FROM pedidos WHERE aparelho = ? AND status = 'pago'").bind(aparelho).first();
  const c = await cortesiaDe(env, aparelho);
  if ((!r || !r.n) && c) return { n: 0, total: 0, desde: c.desde, ultima: null, ultimoValor: null, nivel: c.nivel, cortesia: true };
  if (!r || !r.n) return null;
  const u = await env.DB.prepare("SELECT valor FROM pedidos WHERE aparelho = ? AND status = 'pago' ORDER BY pago_em DESC LIMIT 1").bind(aparelho).first();
  const d = await env.DB.prepare("SELECT MIN(pago_em) AS desde FROM pedidos WHERE aparelho = ? AND status = 'pago'").bind(aparelho).first();
  const total = Math.round(r.total * 100) / 100;
  return Object.assign({ n: r.n, total, desde: d && d.desde, ultima: r.ultima, ultimoValor: u ? u.valor : null, nivel: nivelDoador(total) },
    c ? { nivel: Math.max(nivelDoador(total), c.nivel), cortesia: true } : {});
}
// POST /dono/cortesia {aparelho, nivel?} — só com a chave do administrador
export async function donoCortesia(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!idOk(b.aparelho)) return h.json({ erro: 'aparelho' }, 400, origin);
  const nivel = Math.max(1, Math.min(3, Math.floor(Number(b.nivel) || 1)));
  await env.DB.prepare('INSERT INTO cortesias (aparelho, nivel, desde) VALUES (?, ?, ?) ON CONFLICT (aparelho) DO UPDATE SET nivel = excluded.nivel').bind(b.aparelho, nivel, Date.now()).run();
  const ate = Date.now() + 10 * 365 * DIA, pl = await planoDe(env, b.aparelho);
  if (!pl) await novaConta(env, b.aparelho, ate);
  else if (!(pl.ate > ate - 365 * DIA)) await env.DB.prepare('UPDATE planos SET ate = ? WHERE aparelho = ?').bind(ate, b.aparelho).run();
  await casaAoLigar(env, b.aparelho, pl && pl.ate);   // 10/11: tempo de casa
  return h.json(await contaDe(env, b.aparelho), 200, origin);
}
export async function contaDe(env, aparelho) {
  const p = await planoDe(env, aparelho);
  const conta = { ate: p && p.ate ? p.ate : null, codigo: p ? p.codigo : null, doador: await doadorDe(env, aparelho), renova: await renovaDe(env, aparelho) };
  // 28/10: presente de quem já tinha pago antes do Sócio da Calçada (o app mostra o agradecimento uma vez)
  try { const g = await env.DB.prepare("SELECT dias, ate FROM presentes WHERE aparelho = ? AND tipo = 'fundador'").bind(aparelho).first(); if (g) conta.presente = { tipo: 'fundador', dias: g.dias, ate: g.ate }; } catch (e) {}
  // 17/11: o último presente do administrador (o app mostra o "presente pra você" uma vez)
  try { const g = await env.DB.prepare('SELECT id, tipo, ate FROM presentes_dono WHERE aparelho = ? AND tirado IS NULL ORDER BY em DESC LIMIT 1').bind(aparelho).first(); if (g) conta.presente = { tipo: 'dono:' + g.id, dono: g.tipo, ate: g.ate }; } catch (e) {}
  // 03/11 (pedido do dono): carteira de sócio. O número é a ordem de chegada de cada conta de sócio (o código, que vale
  // para todos os aparelhos dela), pela primeira vez que virou sócio; "desde" é essa data. Nunca muda.
  // 08/12 (auditoria: o número mudava, 0336, 0335, 0334): era recontado a cada vez, e caía quando um plano mais antigo saía da
  // conta (teste, estorno). Agora o número fica gravado em socio_numeros: na primeira vez, todos os de hoje ficam com o número
  // que já mostravam; quem chega depois recebe o próximo.
  // 21/12: o presente de fim de ano (o app mostra até quando vale, quem deu, e a tela dos planos quando acaba). Quem só tem o
  // presente não ganha número de carteira: ele vem na primeira compra
  try { const te = await contaTeste(env, aparelho); if (te) conta.teste = true; const c = te ? await caminhoTeste(env, aparelho) : p && p.ate > Date.now() ? await caminhoDe(env, aparelho) : null; if (c) conta.caminho = c; } catch (e) {}   // 31/12: os 6 dias do sócio novo
  try { const n = await amigoNovidade(env, aparelho); if (n) conta.amigo = n; } catch (e) {}   // 31/12: Traga um amigo
  let soPresente = false;
  try {
    const g = p && p.ate ? await presenteDe(env, aparelho) : null;
    if (g && g.ate === p.ate) {
      conta.natal = { ate: g.ate, via: g.via, de: g.padrinho_nome || null, desde: g.em, pagoAte: g.via === 'passe' ? g.ate_antes : null };
      soPresente = !(await env.DB.prepare('SELECT 1 AS x FROM socio_numeros WHERE codigo = ?').bind(p.codigo).first()) && !(await env.DB.prepare("SELECT 1 AS x FROM pedidos WHERE aparelho = ? AND status = 'pago'").bind(aparelho).first());
    }
  } catch (e) {}
  if (p && p.ate && p.codigo && !soPresente) {
    try {
      const eu = await env.DB.prepare('SELECT MIN(desde) AS d FROM planos WHERE codigo = ? AND ate > 0').bind(p.codigo).first();
      if (eu && eu.d) {
        conta.socio = { numero: await numeroDoSocio(env, p.codigo, eu.d), desde: eu.d };
        conta.socio.casa = await casaDe(env, p.codigo, eu.d);   // 10/11: tempo de casa ("sócio há 3 meses")
      }
    } catch (e) {}
    try { conta.copa = await premiosDe(env, aparelho, p.codigo); } catch (e) {}   // 10/11: troféu, medalhas e participações
    try { const c = await campeaoAte(env, aparelho); if (c) conta.campeaoAte = c; } catch (e) {}   // mesa do campeão
    // 01/12 (dono): a carta de agradecimento de quem entrou na promoção dos planos (o último pedido pago no preço da promoção)
    try {
      const pd = await env.DB.prepare("SELECT id, produto, valor, pago_em FROM pedidos WHERE aparelho = ? AND status = 'pago' ORDER BY pago_em DESC LIMIT 1").bind(aparelho).first();
      const pr = pd && PRODUTOS[pd.produto];
      if (pr && pr.promo && Number(pd.valor) < pr.valor - 0.001) {
        const a = pr.recorrente ? await env.DB.prepare('SELECT promo, pagos, status FROM assinaturas WHERE pedido = ?').bind(pd.id).first() : null;
        conta.promo = { produto: pd.produto, valor: Number(pd.valor), normal: pr.valor, vezes: a && a.promo != null ? a.promo : pr.promo.vezes, ciclo: pr.recorrente || null, dias: pr.dias || null, pago: pd.pago_em, ativa: !!(a && a.status === 'ativa') };
      }
    } catch (e) {}
  }
  return conta;
}

// O Asaas desliga a chave de API que fica 3 meses sem uso (e apaga em 6). Uma leitura por dia (só os dados da conta)
// mantém a chave viva mesmo num mês sem vendas. Roda na rotina diária, só na passada das 21h UTC.
export async function manterChaveAsaas(env) {
  if (!env.ASAAS_API_KEY || new Date().getUTCHours() !== 21) return;
  await asaas(env, '/myAccount/commercialInfo');
}

// POST /pagar {produto, aparelho} -> cria a página de pagamento do Asaas e devolve o link
export async function pagar(req, env, origin, h) {
  if (!env.ASAAS_API_KEY) return h.json({ erro: 'sem-pagamento' }, 503, origin);
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!PRODUTOS[b.produto]) return h.json({ erro: 'produto' }, 400, origin);
  // 24/11 (dono): só os planos à venda (os produtos antigos, como 31 dias por R$ 4,90, ficam só para os pedidos já feitos)
  if (!A_VENDA.includes(b.produto)) return h.json({ erro: 'produto' }, 400, origin);
  if (PRODUTOS[b.produto].livre && valorLivre(b.valor) == null) return h.json({ erro: 'valor', min: LIVRE.min, max: LIVRE.max }, 400, origin);
  const prod = produtoDoPedido(b.produto, PRODUTOS[b.produto].livre ? valorLivre(b.valor) : undefined);
  if (prod.dias && !idOk(b.aparelho)) return h.json({ erro: 'aparelho' }, 400, origin);
  // 11/11: bloqueado por apelido ou foto ofensiva não paga (pagaria e continuaria sem a mesa online); quem burlou o limite paga
  { const bq = idOk(b.aparelho) ? await motivoBloqueio(env, b.aparelho) : null; if (bq && !bq.burla) return h.json({ erro: 'bloqueado' }, 403, origin); }
  const agora = Date.now(), promo = emPromo(prod, env, agora);
  let valor = precoDe(prod, env, agora);   // 28/10: promoção de lançamento
  if (b.produto === 'ap1') { const pp = await promoPessoal(env, b.aparelho); if (pp) valor = pp.valor; }   // 01/12: quem entrou na promoção, até completar 3 meses
  const marca = await h.marcaDoDia(req, env);
  const r = await env.DB.prepare('SELECT COUNT(*) AS n FROM pedidos WHERE marca = ? AND criado_em > ?').bind(marca, Date.now() - 3600000).first();
  if (r && r.n >= PEDIDOS_POR_HORA) return h.json({ erro: 'muitos' }, 429, origin);
  const id = hex(10), site = (env.SITE_URL || h.SITE).replace(/\/$/, '');
  // Sem externalReference de propósito: a conta do Asaas é a mesma do alug+, e o aviso de pagamento do alug+ usa esse campo
  // como id de usuário (sem ele, o alug+ ignora a cobrança). O pedido é achado pelo id do checkout.
  // 28/10: o que renova é uma assinatura do Asaas (só cartão: no Pix a pessoa teria de pagar na mão a cada vez)
  const corpo = {
    billingTypes: prod.recorrente ? ['CREDIT_CARD'] : ['PIX', 'CREDIT_CARD'], chargeTypes: [prod.recorrente ? 'RECURRENT' : 'DETACHED'], minutesToExpire: 60,
    callback: { successUrl: `${site}/?pago=${id}`, cancelUrl: `${site}/?pago=cancelado`, expiredUrl: `${site}/?pago=expirado` },
    items: [{ name: prod.nome, description: prod.desc, quantity: 1, value: valor }]
  };
  if (prod.recorrente) corpo.subscription = { cycle: prod.recorrente, nextDueDate: dataAsaas(agora) };
  const res = await asaas(env, '/checkouts', 'POST', corpo);
  if (res.status !== 200 || !res.j.link || !res.j.id) {
    const det = res.j && res.j.errors && res.j.errors[0] ? res.j.errors[0].description : 'código ' + res.status;
    return h.json({ erro: 'asaas', detalhe: String(det).slice(0, 200) }, 502, origin);
  }
  await env.DB.prepare('INSERT INTO pedidos (id, checkout, aparelho, produto, valor, status, criado_em, marca) VALUES (?, ?, ?, ?, ?, ?, ?, ?)')
    .bind(id, String(res.j.id), idOk(b.aparelho) ? b.aparelho : null, b.produto, valor, 'aberto', Date.now(), marca).run();
  if (prod.recorrente) await env.DB.prepare("INSERT INTO assinaturas (pedido, aparelho, checkout, status, criado_em, produto, valor, promo, pagos) VALUES (?, ?, ?, 'aberta', ?, ?, ?, ?, 0)")
    .bind(id, b.aparelho, String(res.j.id), Date.now(), b.produto, valor, promo ? prod.promo.vezes : 0).run();
  return h.json({ pedido: id, link: res.j.link, checkout: res.j.id, valor }, 201, origin);
}

// GET /pedido/:id -> situação do pagamento (o app pergunta quando volta do Asaas)
export async function pedido(env, origin, h, id) {
  const p = await env.DB.prepare('SELECT produto, status, aparelho, valor FROM pedidos WHERE id = ?').bind(id).first();
  if (!p) return h.json({ erro: 'nao-encontrado' }, 404, origin);
  const prod = produtoDoPedido(p.produto, p.valor) || {};
  const out = { status: p.status, produto: p.produto, plano: !!prod.dias, brinde: !!prod.brinde };
  if (p.status === 'pago' && p.aparelho) {
    const c = await contaDe(env, p.aparelho);
    if (c.codigo) out.codigo = c.codigo;
    if (c.ate) out.ate = c.ate;
    if (c.doador) out.doador = c.doador;
    out.renova = c.renova;   // 28/10
    if (c.amigo) out.amigo = c.amigo;   // 31/12
  }
  return h.json(out, 200, origin);
}

// GET /plano?aparelho= -> até quando o plano vale (e o código para trocar de celular)
export async function plano(env, origin, h, url) {
  const ap = url.searchParams.get('aparelho');
  if (!idOk(ap)) return h.json({ erro: 'aparelho' }, 400, origin);
  await conferirCartao(env, ap);   // 23/12
  return h.json(await contaDe(env, ap), 200, origin);
}

// ---------- 3.39: progresso do jogo guardado para quem apoia ----------
// Só as partes do progresso (nada de chave do dono, código do aparelho, plano ou pedidos). Até 64 KB.
export const PROGRESSO_CHAVES = ['dmz-perfil', 'dmz-historico', 'dmz-nivel', 'dmz-missoes', 'dmz-avatar-montado', 'dmz-conquistas-vistas',
  'dmz-mesa-cor', 'dmz-copa357', 'dmz-laterais', 'dmz-torneio', 'dmz-mesas-rodizio', 'dmz-foto', 'dmz-pedra',
  'dmz-estante', 'dmz-amigos-conhecidos', 'dmz-cartao-medalhas'];   // 23/12: a estante (raras) e o cartão ficavam de fora, e quem trocava de aparelho perdia as raras
// 13/11: com a foto do perfil (até ~120 mil letras) na cópia
const PROGRESSO_MAX = 200 * 1024;
async function apoia(env, aparelho) {
  if (await env.DB.prepare('SELECT 1 AS x FROM planos WHERE aparelho = ?').bind(aparelho).first()) return true;
  return !!(await cortesiaDe(env, aparelho));
}
async function progressoDe(env, aparelho) {
  const r = await env.DB.prepare('SELECT dados, atualizado FROM progresso WHERE aparelho = ?').bind(aparelho).first();
  if (!r) return null;
  try { return { dados: JSON.parse(r.dados), atualizado: r.atualizado }; } catch (e) { return null; }
}
// 12/11: o tamanho do progresso. Os contadores do histórico (mãos, partidas, jogos, galos, batidas) só crescem; a moral
// pode ser recalculada pelo app, por isso só conta quando cai muito (instalação nova, sem nada).
const lerJ = (d, k) => { try { return JSON.parse((d && d[k]) || 'null') || {}; } catch (e) { return {}; } };
function tamanhoProgresso(d) {
  const h = lerJ(d, 'dmz-historico'), n = lerJ(d, 'dmz-nivel');
  return { hist: ['maos', 'partidas', 'jogos', 'galos', 'batidas'].reduce((s, k) => s + (Number(h[k]) || 0), 0), xp: Number(n.xp) || 0 };
}
export function progressoMenor(novo, guardado) {
  const a = tamanhoProgresso(novo), b = tamanhoProgresso(guardado);
  return b.hist > a.hist || (b.hist === a.hist && b.xp > a.xp * 2 + 100);
}
// POST /progresso {aparelho, dados: {chave: texto}} -> guarda (só quem apoia)
export async function guardarProgresso(req, env, origin, h) {
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!b || !idOk(b.aparelho) || !b.dados || typeof b.dados !== 'object') return h.json({ erro: 'dados' }, 400, origin);
  // 22/12 (dono): todo mundo com 18 anos ou mais. Quem não é sócio: só aparelho que o servidor já conhece, nunca menor, sem a foto,
  // até 60 KB e no máximo uma gravação a cada 20 s
  const socio = await apoia(env, b.aparelho);
  if (!socio) {
    if (!(await env.DB.prepare('SELECT 1 AS x FROM jogadores WHERE aparelho = ?').bind(b.aparelho).first())) return h.json({ erro: 'novo' }, 403, origin);
    const m = await env.DB.prepare('SELECT menor FROM jogadores_nome WHERE aparelho = ?').bind(b.aparelho).first();
    if ((m && m.menor) || lerJ(b.dados, 'dmz-perfil').idade !== 'maior') return h.json({ erro: 'idade' }, 403, origin);
    const u = await env.DB.prepare('SELECT atualizado FROM progresso WHERE aparelho = ?').bind(b.aparelho).first();
    if (u && Date.now() - u.atualizado < 20000) return h.json({ erro: 'cedo' }, 429, origin);
  }
  const dados = {};
  for (const k of PROGRESSO_CHAVES) if (typeof b.dados[k] === 'string' && (socio || k !== 'dmz-foto')) dados[k] = b.dados[k];
  const txt = JSON.stringify(dados);
  if (txt.length > (socio ? PROGRESSO_MAX : 60 * 1024)) return h.json({ erro: 'grande' }, 413, origin);
  // 12/11 (o dono reinstalou o app no iPhone e o progresso vazio da instalação nova foi gravado por cima do guardado):
  // um progresso menor não substitui um maior. O servidor mantém o que tem e devolve para o app restaurar.
  if (b.forcar !== true) {
    const atual = await progressoDe(env, b.aparelho);
    if (atual && progressoMenor(dados, atual.dados)) return h.json({ ok: false, maior: atual }, 409, origin);
  }
  await env.DB.prepare('INSERT INTO progresso (aparelho, dados, atualizado) VALUES (?, ?, ?) ON CONFLICT(aparelho) DO UPDATE SET dados = excluded.dados, atualizado = excluded.atualizado')
    .bind(b.aparelho, txt, Date.now()).run();
  return h.json(Object.assign({ ok: true }, socio ? {} : { codigo: await codigoProgresso(env, b.aparelho) }), 200, origin);
}
// 22/12 (dono): o código do progresso de quem não é sócio (o do sócio é o código do plano)
async function codigoProgresso(env, ap) {
  const ja = await env.DB.prepare('SELECT codigo FROM progresso_codigos WHERE aparelho = ?').bind(ap).first();
  if (ja) return ja.codigo;
  for (let i = 0; i < 4; i++) {
    const c = novoCodigo();
    if (await env.DB.prepare('SELECT 1 AS x FROM planos WHERE codigo = ?').bind(c).first()) continue;
    await env.DB.prepare('INSERT OR IGNORE INTO progresso_codigos (codigo, aparelho, em) VALUES (?, ?, ?)').bind(c, ap, Date.now()).run();
    const r = await env.DB.prepare('SELECT codigo FROM progresso_codigos WHERE aparelho = ?').bind(ap).first();
    if (r) return r.codigo;
  }
  return null;
}
// O código digitado não é de plano: se for de um progresso, ele vem para este aparelho e o código passa a ser daqui. Os dois
// aparelhos ficam ligados por 7 dias, para dividirem o limite grátis do dia (trazer o progresso não dá partida a mais)
async function trazerProgresso(env, codigo, para) {
  const c = await env.DB.prepare('SELECT aparelho FROM progresso_codigos WHERE codigo = ?').bind(codigo).first();
  const prog = c && await progressoDe(env, c.aparelho);
  if (!prog) return null;
  if (c.aparelho !== para) {
    const aqui = await progressoDe(env, para);
    if (!aqui || !progressoMenor(prog.dados, aqui.dados)) await env.DB.prepare('INSERT INTO progresso (aparelho, dados, atualizado) VALUES (?, ?, ?) ON CONFLICT(aparelho) DO UPDATE SET dados = excluded.dados, atualizado = excluded.atualizado').bind(para, JSON.stringify(prog.dados), Date.now()).run();
    await env.DB.prepare('DELETE FROM progresso_codigos WHERE aparelho = ?').bind(para).run();
    await env.DB.prepare('UPDATE progresso_codigos SET aparelho = ? WHERE codigo = ?').bind(para, codigo).run();
    const [a, b] = [c.aparelho, para].sort();
    try { await env.DB.prepare('INSERT INTO vinculos (a, b, em) VALUES (?, ?, ?) ON CONFLICT (a, b) DO UPDATE SET em = excluded.em').bind(a, b, Date.now()).run(); } catch (e) {}
    try { await levarRede(env, c.aparelho, para); } catch (e) {}   // 23/12: os amigos vão junto
  }
  return { soProgresso: true, codigo, progresso: prog };
}
// GET /progresso?aparelho= -> o progresso guardado deste aparelho
export async function verProgresso(env, origin, h, url) {
  const ap = url.searchParams.get('aparelho');
  if (!idOk(ap)) return h.json({ erro: 'aparelho' }, 400, origin);
  const p = await progressoDe(env, ap);
  return p ? h.json(p, 200, origin) : h.json({ erro: 'nao-encontrado' }, 404, origin);
}

// POST /plano/trazer {codigo, aparelho} -> leva o plano de outro celular para este
export async function trazerPlano(req, env, origin, h) {
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  const codigo = String(b.codigo || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (!idOk(b.aparelho) || codigo.length !== 8) return h.json({ erro: 'dados' }, 400, origin);
  const marca = await h.marcaDoDia(req, env);
  const t = await env.DB.prepare("SELECT COUNT(*) AS n FROM tentativas WHERE marca = ? AND tipo = 'trazer' AND criado_em > ?").bind(marca, Date.now() - 3600000).first();
  if (t && t.n >= TROCAS_POR_HORA) return h.json({ erro: 'muitas' }, 429, origin);
  await env.DB.prepare("INSERT INTO tentativas (marca, tipo, criado_em) VALUES (?, 'trazer', ?)").bind(marca, Date.now()).run();
  const p = await env.DB.prepare('SELECT aparelho, ate, desde, codigo FROM planos WHERE codigo = ?').bind(codigo).first();   // 01/12: o código vai junto (sem ele, trazer pelo código dava erro desde a 3.62.8)
  if (!p) { const pg = await trazerProgresso(env, codigo, b.aparelho); return pg ? h.json(pg, 200, origin) : h.json({ erro: 'codigo' }, 404, origin); }   // 22/12
  if (p.aparelho !== b.aparelho) await levarPlano(env, p, b.aparelho);
  const conta = await contaDe(env, b.aparelho), prog = await progressoDe(env, b.aparelho);
  return h.json(Object.assign(conta, prog ? { progresso: prog } : {}), 200, origin);
}
// leva o plano (e o que vem com ele) do aparelho p.aparelho para o aparelho "para"
async function levarPlano(env, p, para) {
  const b = { aparelho: para }, codigo = p.codigo;
  {
    const aqui = await planoDe(env, b.aparelho);
    // 09/12 (conferência do dono: 2 sócios perderam 6 e 10 dias): quem comprou de novo no celular novo e depois trouxe o plano
    // do antigo ficava só com o maior dos dois. Com tempo valendo nos dois, o que sobra de cada um soma.
    const agora = Date.now(), sobra = x => Math.max(0, (x || 0) - agora);
    const lado = { aparelho: b.aparelho, ate: (aqui && aqui.ate) || 0 }, doNatal = await ateNaTroca(env, p, lado, agora);   // 21/12: dois presentes não somam
    const ate = doNatal != null ? doNatal : p.ate > agora && aqui && aqui.ate > agora && aqui.codigo !== codigo ? agora + sobra(p.ate) + sobra(aqui.ate) : Math.max(p.ate, lado.ate);
    await env.DB.prepare('DELETE FROM planos WHERE aparelho = ?').bind(b.aparelho).run();
    await env.DB.prepare('UPDATE planos SET aparelho = ?, ate = ? WHERE codigo = ?').bind(b.aparelho, ate, codigo).run();
    try { await levarPresente(env, p, lado); } catch (e) {}   // 21/12
    try { await amigoLevar(env, p.aparelho, b.aparelho); } catch (e) {}   // 31/12
    // as doações vêm junto (o selo ♥ e o avatar do doador acompanham o código)
    await env.DB.prepare('UPDATE pedidos SET aparelho = ? WHERE aparelho = ?').bind(b.aparelho, p.aparelho).run();
    // e a foto da mesa online também
    if (await env.DB.prepare('SELECT 1 FROM fotos WHERE aparelho = ?').bind(p.aparelho).first()) {
      await env.DB.prepare('DELETE FROM fotos WHERE aparelho = ?').bind(b.aparelho).run();
      await env.DB.prepare('UPDATE fotos SET aparelho = ? WHERE aparelho = ?').bind(b.aparelho, p.aparelho).run();
    }
    try { await env.DB.prepare('UPDATE OR IGNORE presentes SET aparelho = ? WHERE aparelho = ?').bind(b.aparelho, p.aparelho).run(); } catch (e) {}
    // 10/11 (pedido do dono): a cortesia também vai junto (estrela e coração de sócio no aparelho novo, como quem pagou)
    try {
      if (await env.DB.prepare('SELECT 1 FROM cortesias WHERE aparelho = ?').bind(p.aparelho).first()) {
        await env.DB.prepare('DELETE FROM cortesias WHERE aparelho = ?').bind(b.aparelho).run();
        await env.DB.prepare('UPDATE cortesias SET aparelho = ? WHERE aparelho = ?').bind(b.aparelho, p.aparelho).run();
      }
    } catch (e) {}
    // 28/10: e a assinatura (a renovação do mês continua caindo no aparelho novo)
    await env.DB.prepare('UPDATE assinaturas SET aparelho = ? WHERE aparelho = ?').bind(b.aparelho, p.aparelho).run();
    // 3.39: e o progresso do jogo guardado
    if (await env.DB.prepare('SELECT 1 FROM progresso WHERE aparelho = ?').bind(p.aparelho).first()) {
      await env.DB.prepare('DELETE FROM progresso WHERE aparelho = ?').bind(b.aparelho).run();
      await env.DB.prepare('UPDATE progresso SET aparelho = ? WHERE aparelho = ?').bind(b.aparelho, p.aparelho).run();
      try { await env.DB.prepare('DELETE FROM progresso_codigos WHERE aparelho = ?').bind(b.aparelho).run(); await env.DB.prepare('UPDATE progresso_codigos SET aparelho = ? WHERE aparelho = ?').bind(b.aparelho, p.aparelho).run(); } catch (e) {}   // 22/12
    }
  }
  if (p.aparelho !== b.aparelho) await levarIdentidade(env, p.aparelho, b.aparelho);
}
// 02/12 (dono: "Quando o usuário troca de aparelho pra jogar, os dados não seguem juntos"): o resto que é da pessoa vai junto com
// o plano. O que o aparelho novo já tinha no mesmo período (ranking, Calçada, placares, Desafio) é somado. Cada parte por conta
// própria: se uma falhar, o plano e as outras seguem.
async function levarIdentidade(env, de, para) {
  const run = async (sql, ...v) => { try { await env.DB.prepare(sql).bind(...v).run(); } catch (e) {} };
  const tem = async (sql, ...v) => { try { return !!(await env.DB.prepare(sql).bind(...v).first()); } catch (e) { return false; } };
  // a Turma: quem leva a Turma do aparelho antigo deixa a do novo (se tinha)
  if (await tem('SELECT 1 FROM turma_membros WHERE aparelho = ?', de)) {
    await run('DELETE FROM turma_membros WHERE aparelho = ?', para);
    await run('UPDATE turma_membros SET aparelho = ? WHERE aparelho = ?', para, de);
  }
  await run('UPDATE turmas SET criador = ? WHERE criador = ?', para, de);
  await run('UPDATE OR IGNORE turma_fora SET aparelho = ? WHERE aparelho = ?', para, de);
  await run("UPDATE turma_pedidos SET aparelho = ? WHERE aparelho = ? AND estado = 'aberto'", para, de);
  // os pontos do Desafio e a marca de Turma campeã
  await run(`INSERT INTO desafio_membros (edicao, turma, aparelho, pontos, ultimo) SELECT edicao, turma, ?, pontos, ultimo FROM desafio_membros WHERE aparelho = ?
    ON CONFLICT (edicao, turma, aparelho) DO UPDATE SET pontos = pontos + excluded.pontos, ultimo = MAX(COALESCE(ultimo, 0), COALESCE(excluded.ultimo, 0))`, para, de);
  await run('DELETE FROM desafio_membros WHERE aparelho = ?', de);
  await run(`INSERT INTO carnaval_vit (dia, aparelho, turma, n, em) SELECT dia, ?, turma, n, em FROM carnaval_vit WHERE aparelho = ?
    ON CONFLICT (dia, aparelho, turma) DO UPDATE SET n = MIN(2, n + excluded.n), em = MAX(em, excluded.em)`, para, de);   // 30/12: Desafio Carnaval (até 2 por dia)
  await run('DELETE FROM carnaval_vit WHERE aparelho = ?', de);
  await run('INSERT OR IGNORE INTO desafio_campeas_membros (edicao, aparelho) SELECT edicao, ? FROM desafio_campeas_membros WHERE aparelho = ?', para, de);
  await run('DELETE FROM desafio_campeas_membros WHERE aparelho = ?', de);
  // o ranking e a Calçada, somados por período (o apelido que fica é o do aparelho novo, se ele já estava lá)
  await run(`INSERT INTO ranking (periodo, aparelho, nome, av, nv, ganhas, jogadas, atualizado) SELECT periodo, ?, nome, av, nv, ganhas, jogadas, atualizado FROM ranking WHERE aparelho = ?
    ON CONFLICT (periodo, aparelho) DO UPDATE SET ganhas = ganhas + excluded.ganhas, jogadas = jogadas + excluded.jogadas, atualizado = MAX(atualizado, excluded.atualizado)`, para, de);
  await run('DELETE FROM ranking WHERE aparelho = ?', de);
  await run(`INSERT INTO calcada (periodo, aparelho, nome, av, nv, pontos, ganhas, jogadas, ganhas_gente, jogadas_gente, atualizado)
    SELECT periodo, ?, nome, av, nv, pontos, ganhas, jogadas, ganhas_gente, jogadas_gente, atualizado FROM calcada WHERE aparelho = ?
    ON CONFLICT (periodo, aparelho) DO UPDATE SET pontos = pontos + excluded.pontos, ganhas = ganhas + excluded.ganhas, jogadas = jogadas + excluded.jogadas,
      ganhas_gente = ganhas_gente + excluded.ganhas_gente, jogadas_gente = jogadas_gente + excluded.jogadas_gente, atualizado = MAX(atualizado, excluded.atualizado)`, para, de);
  await run('DELETE FROM calcada WHERE aparelho = ?', de);
  // os placares das noites de evento
  for (const t of ['sexta_placar', 'segunda_placar', 'intervalo_placar']) {
    await run(`INSERT INTO ${t} (dia, aparelho, nome, partidas, vitorias, galos, em) SELECT dia, ?, nome, partidas, vitorias, galos, em FROM ${t} WHERE aparelho = ?
      ON CONFLICT (dia, aparelho) DO UPDATE SET partidas = partidas + excluded.partidas, vitorias = vitorias + excluded.vitorias, galos = galos + excluded.galos, em = MAX(COALESCE(em, 0), COALESCE(excluded.em, 0))`, para, de);
    await run(`DELETE FROM ${t} WHERE aparelho = ?`, de);
  }
  await run(`INSERT INTO sabado_placar (dia, aparelho, nome, partidas, vitorias, galos, carrocas, pontos, em) SELECT dia, ?, nome, partidas, vitorias, galos, carrocas, pontos, em FROM sabado_placar WHERE aparelho = ?
    ON CONFLICT (dia, aparelho) DO UPDATE SET partidas = partidas + excluded.partidas, vitorias = vitorias + excluded.vitorias, galos = galos + excluded.galos, carrocas = carrocas + excluded.carrocas,
      pontos = pontos + excluded.pontos, em = MAX(COALESCE(em, 0), COALESCE(excluded.em, 0))`, para, de);
  await run('DELETE FROM sabado_placar WHERE aparelho = ?', de);
  // os títulos (Rei da Calçada, Campeão do Mês, Campeão do Sábado, Copa): o selo e a foto da Galeria acompanham a pessoa
  await run('UPDATE campeoes SET aparelho = ? WHERE aparelho = ?', para, de);
  await run('UPDATE sabado_campeao SET aparelho = ? WHERE aparelho = ?', para, de);
  await run('UPDATE sabado_campeao SET lider = ? WHERE lider = ?', para, de);
  await run('UPDATE OR IGNORE copa_premios SET aparelho = ? WHERE aparelho = ?', para, de);
  // o sexo do perfil (para os títulos no feminino), a marca de fora do ranking e as conversas com o suporte
  await run('INSERT OR IGNORE INTO perfil_sexo (aparelho, sx, em) SELECT ?, sx, em FROM perfil_sexo WHERE aparelho = ?', para, de);
  await run('INSERT OR IGNORE INTO termos_aceite (aparelho, versao, em) SELECT ?, versao, em FROM termos_aceite WHERE aparelho = ?', para, de);   // 01/01/2027
  await run('INSERT OR IGNORE INTO ranking_fora (aparelho, em) SELECT ?, em FROM ranking_fora WHERE aparelho = ?', para, de);
  await run('UPDATE suporte SET aparelho = ? WHERE aparelho = ?', para, de);
  await levarRede(env, de, para);   // 23/12: os amigos vão junto
}

// ---------- 01/12 (dono): o plano que ficou em outro aparelho da mesma pessoa ----------
// Ex.: pagou no navegador como "Raymar Pedrosa" e joga no app instalado como "Raymar" (para o jogo, outro aparelho). Acha um
// plano valendo em outro aparelho com o apelido igual ou parecido (um começa com o outro) que já esteve na mesma internet:
// os dois ligados pela regra da pessoa (nos últimos 7 dias), os dois na mesma internet num dos últimos dias, ou a internet de
// agora igual à do dia do pagamento. Só um plano: se forem dois ou mais, não traz (pode ser outra pessoa).
async function sha256hex(t) { const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join(''); }
async function um(env, sql, ...v) { try { return await env.DB.prepare(sql).bind(...v).first(); } catch (e) { return null; } }
async function planoIrmao(req, env, aparelho, nome) {
  if (!idOk(aparelho)) return null;
  const aqui = await planoDe(env, aparelho); if (aqui && aqui.ate > Date.now()) return null;
  const ks = new Set([nomeChave(nome)]);
  for (const t of ['jogadores_nome', 'presenca']) { const r = await um(env, `SELECT nome FROM ${t} WHERE aparelho = ?`, aparelho); if (r && r.nome) ks.add(nomeChave(r.nome)); }
  const meus = [...ks].filter(k => k.length >= 4); if (!meus.length) return null;
  const parece = k => !!k && k.length >= 4 && meus.some(m => m === k || parecidos(m, k));
  let ativos = [];
  try { ativos = (await env.DB.prepare('SELECT p.aparelho, p.ate, (SELECT nome FROM jogadores_nome WHERE aparelho = p.aparelho) AS n1, (SELECT nome FROM presenca WHERE aparelho = p.aparelho) AS n2 FROM planos p WHERE p.ate > ? AND p.aparelho <> ?').bind(Date.now(), aparelho).all()).results || []; } catch (e) { return null; }
  const cand = ativos.filter(p => parece(nomeChave(p.n1)) || parece(nomeChave(p.n2)));
  if (!cand.length || cand.length > 8) return null;
  const ip = req.headers.get('cf-connecting-ip') || '';
  const certos = [];
  for (const p of cand) {
    const [a, b] = [aparelho, p.aparelho].sort();
    // 15/12 (auditoria de segurança): no 4G muita gente sai pelo mesmo endereço de internet, então um dia só não prova que é a
    // mesma casa. Agora precisa de 2 dias diferentes na mesma internet (o vínculo dos 2 aparelhos conta como um dia)
    const dias = new Set();
    if (await um(env, 'SELECT 1 AS x FROM vinculos WHERE a = ? AND b = ? AND em > ?', a, b, Date.now() - 7 * DIA)) dias.add('vinculo');
    try { for (const r of (await env.DB.prepare("SELECT DISTINCT d1.dia AS dia FROM pessoa_dia d1 JOIN pessoa_dia d2 ON d2.dia = d1.dia AND d2.marca = d1.marca WHERE d1.aparelho = ? AND d2.aparelho = ? AND d1.marca <> '' LIMIT 3").bind(aparelho, p.aparelho).all()).results || []) dias.add(r.dia); } catch (e) {}
    if (dias.size < 2 && ip) {
      let peds = [];
      try { peds = (await env.DB.prepare("SELECT marca, criado_em FROM pedidos WHERE aparelho = ? AND status = 'pago' AND marca IS NOT NULL ORDER BY criado_em DESC LIMIT 6").bind(p.aparelho).all()).results || []; } catch (e) {}
      for (const x of peds) { const dia = new Date(x.criado_em).toISOString().slice(0, 10); if (!dias.has(dia) && (await sha256hex(ip + '|' + dia + '|' + salRede(env, dia))).slice(0, 24) === x.marca) dias.add(dia); if (dias.size >= 2) break; }
    }
    if (dias.size >= 2) certos.push(p);
  }
  if (certos.length !== 1) return null;
  // 15/12 (auditoria do dono): alguém da mesma casa, com apelido parecido, podia puxar o plano do sócio para o próprio celular.
  // Agora só leva sozinho se o celular onde o plano está ficou 7 dias sem abrir o jogo; com ele em uso, só pelo código do plano
  const ult = await um(env, 'SELECT MAX(COALESCE((SELECT ultimo FROM jogadores WHERE aparelho = ?), 0), COALESCE((SELECT visto_em FROM presenca WHERE aparelho = ?), 0)) AS u', certos[0].aparelho, certos[0].aparelho);
  return !ult || ult.u > Date.now() - 7 * DIA ? null : certos[0];   // sem conseguir conferir, não leva
}
// GET /plano/irmao?aparelho=&nome= -> { achou, ate } (nada do outro aparelho: nem apelido, nem código)
export async function irmaoVer(req, env, origin, h, url) {
  const p = await planoIrmao(req, env, url.searchParams.get('aparelho'), String(url.searchParams.get('nome') || '').slice(0, 40)).catch(() => null);
  return h.json(p ? { achou: true, ate: p.ate } : { achou: false }, 200, origin);
}
// 31/12 (dono, caso de quem pagou 3 vezes em 2 dias): GET /plano/mesmo?aparelho=&nome= -> antes de pagar: já tem sócio com este apelido e o
// plano pago valendo em outro aparelho? Só responde sim ou não (quem é sócio já aparece no ranking); nunca o código nem a data. Apelido comum
// (uma palavra só, em mais de 4 aparelhos) não conta: seria outra pessoa
export async function mesmoApelido(req, env, origin, h, url) {
  const nao = () => h.json({ achou: false }, 200, origin), ap = url.searchParams.get('aparelho'), nome = String(url.searchParams.get('nome') || '').trim().slice(0, 40), k = nomeChave(nome);
  if (!idOk(ap) || k.length < 4) return nao();
  const agora = Date.now(), aqui = await planoDe(env, ap); if (aqui && aqui.ate > agora) return nao();
  const tem = await um(env, `SELECT 1 AS x FROM jogadores_nome n JOIN planos p ON p.aparelho = n.aparelho WHERE ${CHAVE_SQL.replace('lower(nome)', 'lower(n.nome)')} = ? AND n.menor = 0 AND p.ate > ? AND p.aparelho <> ?
    AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago') LIMIT 1`, k, agora, ap);
  if (!tem) return nao();
  if (nome.split(/\s+/).length < 2) { const c = await um(env, `SELECT COUNT(*) AS n FROM jogadores_nome WHERE ${CHAVE_SQL} = ? AND aparelho <> ?`, k, ap); if (!c || c.n > 4) return nao(); }
  return h.json({ achou: true }, 200, origin);
}
// POST /plano/irmao {aparelho, nome} -> traz o plano achado para este aparelho (o mesmo do código: o plano vale em um por vez)
export async function irmaoTrazer(req, env, origin, h) {
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!idOk(b.aparelho)) return h.json({ erro: 'dados' }, 400, origin);
  const marca = await h.marcaDoDia(req, env);
  const t = await env.DB.prepare("SELECT COUNT(*) AS n FROM tentativas WHERE marca = ? AND tipo = 'irmao' AND criado_em > ?").bind(marca, Date.now() - 3600000).first();
  if (t && t.n >= TROCAS_POR_HORA) return h.json({ erro: 'muitas' }, 429, origin);
  await env.DB.prepare("INSERT INTO tentativas (marca, tipo, criado_em) VALUES (?, 'irmao', ?)").bind(marca, Date.now()).run();
  const p = await planoIrmao(req, env, b.aparelho, String(b.nome || '').slice(0, 40));
  if (!p) return h.json({ erro: 'nao-achou' }, 404, origin);
  const pl = await env.DB.prepare('SELECT aparelho, ate, desde, codigo FROM planos WHERE aparelho = ?').bind(p.aparelho).first();
  if (!pl || !(pl.ate > Date.now())) return h.json({ erro: 'nao-achou' }, 404, origin);
  await levarPlano(env, pl, b.aparelho);
  const conta = await contaDe(env, b.aparelho), prog = await progressoDe(env, b.aparelho);
  return h.json(Object.assign(conta, prog ? { progresso: prog } : {}), 200, origin);
}

// POST /asaas/webhook -> o Asaas avisa que o pagamento foi feito
export async function webhook(req, env, origin, h) {
  const tok = req.headers.get('asaas-access-token') || '';
  if (!env.ASAAS_WEBHOOK_TOKEN || tok !== env.ASAAS_WEBHOOK_TOKEN) return new Response('nao-autorizado', { status: 401 });
  let b; try { b = await req.json(); } catch (e) { return new Response('ok'); }
  // o Asaas pode mandar o mesmo aviso mais de uma vez: cada evento conta uma vez só
  if (b.id) {
    const res = await env.DB.prepare('INSERT OR IGNORE INTO eventos_asaas (id, recebido_em) VALUES (?, ?)').bind(String(b.id), Date.now()).run();
    if (!mudou(res)) return new Response('ok');
  }
  if (b.event === 'CHECKOUT_PAID' && b.checkout) {
    const c = b.checkout;
    const p = await env.DB.prepare('SELECT id, aparelho, produto, status, valor FROM pedidos WHERE checkout = ? OR id = ?').bind(String(c.id || ''), String(c.externalReference || '')).first();
    if (p && c.customer && p.status !== 'pago') await registrarPagador(env, p.id, String(c.customer));   // 22/12: quem pagou, antes de ligar o plano
    if (p) await pedidoPago(env, p);
    // 28/10: assinatura (mensal que renova): guarda o cliente do Asaas e procura a assinatura criada pelo checkout
    if (p) {
      const a = await env.DB.prepare('SELECT * FROM assinaturas WHERE pedido = ?').bind(p.id).first();
      if (a) {
        await env.DB.prepare("UPDATE assinaturas SET status = CASE WHEN status = 'aberta' THEN 'ativa' ELSE status END, pago_em = COALESCE(pago_em, ?), cliente = COALESCE(cliente, ?), pagos = MAX(pagos, 1) WHERE pedido = ?")
          .bind(Date.now(), c.customer ? String(c.customer) : null, p.id).run();
        if (!a.assinatura) await ligarAssinatura(env, p.id);
        await reajustar(env, p.id);
      }
    }
  }
  // 28/10: assinatura criada / cancelada no Asaas
  if (b.subscription && /^SUBSCRIPTION_/.test(b.event || '')) {
    const s = b.subscription;
    if (b.event === 'SUBSCRIPTION_CREATED') { const a = await achaAssinatura(env, { assinatura: s.id, checkout: s.checkoutSession || s.checkout, cliente: s.customer, valor: s.value, ciclo: s.cycle }); if (a) await reajustar(env, a.pedido); }
    if (b.event === 'SUBSCRIPTION_DELETED' || b.event === 'SUBSCRIPTION_INACTIVATED')
      await env.DB.prepare("UPDATE assinaturas SET status = 'cancelada', cancelada_em = COALESCE(cancelada_em, ?) WHERE assinatura = ?").bind(Date.now(), String(s.id || '')).run();
  }
  // 28/10: cobrança de uma assinatura paga (o primeiro mês e os seguintes)
  if ((b.event === 'PAYMENT_CONFIRMED' || b.event === 'PAYMENT_RECEIVED') && b.payment && b.payment.subscription) await mesDaAssinatura(env, b.payment);
  if ((b.event === 'CHECKOUT_CANCELED' || b.event === 'CHECKOUT_EXPIRED') && b.checkout) {
    await env.DB.prepare("UPDATE pedidos SET status = ? WHERE checkout = ? AND status = 'aberto'").bind(b.event === 'CHECKOUT_CANCELED' ? 'cancelado' : 'expirado', String(b.checkout.id || '')).run();
    await env.DB.prepare("UPDATE assinaturas SET status = 'desistiu' WHERE checkout = ? AND status = 'aberta'").bind(String(b.checkout.id || '')).run();   // 28/10
  }
  return new Response('ok');
}

// 22/12 (conferência do dono: 12 dos "não renovou" tinham pago de novo em outro aparelho, com código novo). Quem já foi sócio, deixou
// o plano acabar e paga de novo num aparelho que não tem plano nem pagamento próprio, com o mesmo pagador no Asaas e o mesmo
// apelido (ou parecido), volta para o código de antes: o número de sócio, o tempo de casa (se voltou em até 7 dias) e os
// pagamentos ficam juntos, e a renovação conta como renovação. Plano ainda valendo no outro aparelho não se mexe (pode ser
// outra pessoa da casa pagando com o mesmo CPF); nesse caso as contas juntam pelo grupo (pessoas.js) sem tirar nada de ninguém.
async function unirCodigoAntigo(env, pedidoId, aparelho) {
  const g = await um(env, 'SELECT pessoa FROM pagadores WHERE pedido = ?', pedidoId);
  if (!g || !g.pessoa || !idOk(aparelho)) return false;
  const agora = Date.now(), aqui = await planoDe(env, aparelho);
  if (aqui && aqui.ate > agora) return false;
  if (await um(env, "SELECT 1 AS x FROM pedidos WHERE aparelho = ? AND status = 'pago' AND id <> ?", aparelho, pedidoId)) return false;
  if (await cortesiaDe(env, aparelho)) return false;
  const nomesDe = async ap => {
    const l = (await env.DB.prepare(`SELECT nome FROM jogadores_nome WHERE aparelho = ?1 UNION SELECT nome FROM presenca WHERE aparelho = ?1
      UNION SELECT nome FROM jogadores_vistos WHERE aparelho = ?1 UNION SELECT nome FROM apelidos_hist WHERE aparelho = ?1 UNION SELECT nome FROM ranking WHERE aparelho = ?1`).bind(ap).all()).results || [];
    return new Set(l.map(r => nomeChave(r.nome)).filter(Boolean));
  };
  const meus = await nomesDe(aparelho); if (!meus.size) return false;
  const cand = (await env.DB.prepare(`SELECT p.aparelho, p.codigo, p.ate FROM planos p WHERE p.aparelho <> ? AND p.ate > 0 AND p.ate <= ?
      AND p.aparelho NOT LIKE 'teste-%' AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)
      AND EXISTS (SELECT 1 FROM pedidos d JOIN pagadores x ON x.pedido = d.id WHERE d.aparelho = p.aparelho AND d.status = 'pago' AND x.pessoa = ?)
    ORDER BY p.ate DESC LIMIT 5`).bind(aparelho, agora, g.pessoa).all()).results || [];
  let velho = null;
  for (const c of cand) if (apelidosParecidos(meus, await nomesDe(c.aparelho))) { velho = c; break; }
  if (!velho) return false;
  await env.DB.prepare('DELETE FROM planos WHERE aparelho = ?').bind(aparelho).run();
  await env.DB.prepare('UPDATE planos SET aparelho = ? WHERE aparelho = ?').bind(aparelho, velho.aparelho).run();
  await env.DB.prepare('UPDATE pedidos SET aparelho = ? WHERE aparelho = ?').bind(aparelho, velho.aparelho).run();
  await env.DB.prepare('UPDATE assinaturas SET aparelho = ? WHERE aparelho = ?').bind(aparelho, velho.aparelho).run();
  try { await env.DB.prepare('INSERT INTO codigos_unidos (codigo, de, para, codigo_novo, pedido, em) VALUES (?, ?, ?, ?, ?, ?)').bind(velho.codigo, velho.aparelho, aparelho, aqui ? aqui.codigo : null, pedidoId, agora).run(); } catch (e) {}
  try { await amigoLevar(env, velho.aparelho, aparelho); } catch (e) {}   // 31/12
  esquecerGrupos();
  return true;
}
// Pedido pago (checkout ou primeira cobrança da assinatura): liga o plano uma vez só
async function pedidoPago(env, p) {
  if (!p || p.status === 'pago') return false;
  const res = await env.DB.prepare("UPDATE pedidos SET status = 'pago', pago_em = ? WHERE id = ? AND status <> 'pago'").bind(Date.now(), p.id).run();
  if (!mudou(res)) return false;
  const prod = produtoDoPedido(p.produto, p.valor);
  if (prod && p.aparelho) {
    if (prod.dias || prod.brinde) { try { await unirCodigoAntigo(env, p.id, p.aparelho); } catch (e) {} }   // 22/12: quem já foi sócio e pagou em outro aparelho
    if (prod.dias || prod.brinde) await ligarPlano(env, p.aparelho, prod.dias || prod.brinde);
    else await garantirConta(env, p.aparelho);
    try { await amigoPago(env, p, prod.dias || 0, ligarPlano); } catch (e) {}   // 31/12: veio pelo convite de alguém: 7 dias para os dois
  }
  return true;
}
// ---------- 28/10: assinatura (Sócio da Calçada mensal, trimestral ou anual, renova sozinho no cartão) ----------
// O Asaas não diz no aviso do checkout qual assinatura ele criou; ligamos pelo que vier primeiro: o checkout de origem
// (checkoutSession), o cliente criado no pagamento ou a busca das assinaturas desse cliente.
async function achaAssinatura(env, { assinatura, checkout, cliente, valor, ciclo }) {
  if (!assinatura) return null;
  let a = await env.DB.prepare('SELECT * FROM assinaturas WHERE assinatura = ?').bind(String(assinatura)).first();
  if (!a && checkout) a = await env.DB.prepare('SELECT * FROM assinaturas WHERE checkout = ? AND assinatura IS NULL').bind(String(checkout)).first();
  if (!a && cliente) a = await env.DB.prepare('SELECT * FROM assinaturas WHERE cliente = ? AND assinatura IS NULL ORDER BY criado_em DESC LIMIT 1').bind(String(cliente)).first();
  // último recurso (só no aviso de assinatura criada): o único pedido de assinatura aberto nas últimas 2 horas com o mesmo
  // produto, se o valor e o ciclo baterem (a conta do Asaas é a mesma do alug+: assinatura de outro valor nunca liga aqui)
  const prodC = !a && ciclo ? Object.keys(PRODUTOS).find(k => PRODUTOS[k].recorrente === ciclo) : null;
  if (prodC) {
    const { results } = await env.DB.prepare("SELECT * FROM assinaturas WHERE assinatura IS NULL AND produto = ? AND status IN ('aberta', 'ativa') AND aparelho NOT LIKE 'teste-publicacao-%' AND criado_em > ? AND ABS(COALESCE(valor, 0) - ?) < 0.005 LIMIT 2")
      .bind(prodC, Date.now() - 2 * 3600000, Number(valor) || 0).all();
    if (results && results.length === 1) a = results[0];
  }
  if (!a) return null;
  if (!a.assinatura || (cliente && !a.cliente)) {
    await env.DB.prepare('UPDATE assinaturas SET assinatura = COALESCE(assinatura, ?), cliente = COALESCE(cliente, ?) WHERE pedido = ?').bind(String(assinatura), cliente ? String(cliente) : null, a.pedido).run();
    a = await env.DB.prepare('SELECT * FROM assinaturas WHERE pedido = ?').bind(a.pedido).first();
  }
  return a;
}
// Procura no Asaas a assinatura do cliente deste pedido (quando o aviso não trouxe)
async function ligarAssinatura(env, pedidoId) {
  const a = await env.DB.prepare('SELECT * FROM assinaturas WHERE pedido = ?').bind(pedidoId).first();
  if (!a) return null;
  if (a.assinatura) return a.assinatura;
  if (!env.ASAAS_API_KEY) return null;
  try {
    // pelo cliente; sem ele, as assinaturas mais novas da conta que vieram deste checkout
    const r = await asaas(env, a.cliente ? '/subscriptions?customer=' + encodeURIComponent(a.cliente) + '&limit=10' : '/subscriptions?limit=30');
    const lista = (r.j && r.j.data) || [];
    for (const s of lista) {
      if (!s || !s.id || s.deleted) continue;
      if (!a.cliente && String(s.checkoutSession || '') !== String(a.checkout || '-')) continue;
      if (await env.DB.prepare('SELECT 1 FROM assinaturas WHERE assinatura = ?').bind(String(s.id)).first()) continue;
      await env.DB.prepare('UPDATE assinaturas SET assinatura = ? WHERE pedido = ? AND assinatura IS NULL').bind(String(s.id), a.pedido).run();
      return String(s.id);
    }
  } catch (e) {}
  return null;
}
// Uma cobrança paga da assinatura. A primeira já ligou pelo checkout (ou liga aqui, se este aviso chegar antes); as
// seguintes viram um pedido pago novo (entram no painel e no selo ♥) e somam o tempo do plano (31, 92 ou 366 dias).
// Cada cobrança conta uma vez. Depois da última com o preço da promoção, o valor da assinatura passa para o normal.
async function mesDaAssinatura(env, pay) {
  const a = await achaAssinatura(env, { assinatura: pay.subscription, checkout: pay.checkoutSession, cliente: pay.customer });
  if (!a) return;   // não é do jogo (a conta do Asaas é a mesma do alug+)
  const prod = PRODUTOS[a.produto] || PRODUTOS.apm;
  const primeiro = !pay.dueDate || String(pay.dueDate).slice(0, 10) <= diaBRde(a.criado_em + 3 * DIA);
  if (primeiro) {
    const p = await env.DB.prepare('SELECT id, aparelho, produto, status, valor FROM pedidos WHERE id = ?').bind(a.pedido).first();
    if (p && p.status !== 'pago' && pay.customer) await registrarPagador(env, p.id, String(pay.customer));   // 22/12
    if (p && p.status !== 'pago') await pedidoPago(env, p);
    await env.DB.prepare("UPDATE assinaturas SET status = CASE WHEN status = 'aberta' THEN 'ativa' ELSE status END, pago_em = COALESCE(pago_em, ?), pagos = MAX(pagos, 1) WHERE pedido = ?").bind(Date.now(), a.pedido).run();
    await reajustar(env, a.pedido);
    return;
  }
  const chave = 'pay:' + String(pay.id || ''), id = hex(10), agora = Date.now(), valor = Number(pay.value) || prod.valor;
  if (!pay.id) return;
  const res = await env.DB.prepare(`INSERT INTO pedidos (id, checkout, aparelho, produto, valor, status, criado_em, pago_em, marca)
    SELECT ?, ?, ?, ?, ?, 'pago', ?, ?, NULL WHERE NOT EXISTS (SELECT 1 FROM pedidos WHERE checkout = ?)`).bind(id, chave, a.aparelho, a.produto || 'apm', valor, agora, agora, chave).run();
  if (mudou(res)) {
    if (pay.customer) await registrarPagador(env, id, String(pay.customer));   // 22/12
    await ligarPlano(env, a.aparelho, prod.dias);
    await env.DB.prepare('UPDATE assinaturas SET pagos = MAX(pagos, 1) + 1 WHERE pedido = ?').bind(a.pedido).run();
    await reajustar(env, a.pedido);
  }
}
// Fim da promoção de uma assinatura: paga a última cobrança com o preço promocional, o valor da assinatura no Asaas passa
// para o normal (as cobranças já geradas e ainda não pagas também: updatePendingPayments). No cartão, o Asaas só deixa
// mudar o valor com a tokenização liberada na conta; se não der, guarda o erro (aparece na Área do dono) e tenta de novo
// na rotina (no máximo a cada 6 horas). Quem assina sem promoção já paga o normal desde o começo.
export async function reajustar(env, pedidoId, forcar) {
  const a = await env.DB.prepare('SELECT * FROM assinaturas WHERE pedido = ?').bind(pedidoId).first();
  if (!a || a.reajustada || !(a.promo > 0) || a.pagos < a.promo || a.status !== 'ativa') return false;
  const prod = PRODUTOS[a.produto]; if (!prod) return false;
  if (!forcar && a.reajuste_tentado && Date.now() - a.reajuste_tentado < 6 * 3600000) return false;
  const sub = a.assinatura || await ligarAssinatura(env, a.pedido);
  if (!sub || !env.ASAAS_API_KEY) return false;
  await env.DB.prepare('UPDATE assinaturas SET reajuste_tentado = ? WHERE pedido = ?').bind(Date.now(), a.pedido).run();
  let r;
  try { r = await asaas(env, '/subscriptions/' + encodeURIComponent(sub), 'PUT', { value: prod.valor, updatePendingPayments: true }); }
  catch (e) { r = { status: 0, j: {} }; }
  if (r.status === 200 && (!r.j || r.j.value == null || Math.abs(Number(r.j.value) - prod.valor) < 0.005)) {
    await env.DB.prepare('UPDATE assinaturas SET reajustada = ?, reajuste_erro = NULL WHERE pedido = ?').bind(Date.now(), a.pedido).run();
    return true;
  }
  const det = r.j && r.j.errors && r.j.errors[0] ? r.j.errors[0].description : 'código ' + r.status;
  await env.DB.prepare('UPDATE assinaturas SET reajuste_erro = ? WHERE pedido = ?').bind(String(det).slice(0, 160), a.pedido).run();
  return false;
}
// ---------- 01/12 (dono: "controle rígido dos sócios da promoção, para não cobrarmos indevidamente ou de forma errada") ----------
// Cada assinatura do jogo é conferida no Asaas uma vez por dia (só leitura; a única coisa que ele refaz é o cancelamento que o
// próprio sócio pediu, se o Asaas ainda estiver ativo): o valor de cada cobrança paga, das que vão vencer e da próxima, contra
// o prometido (o preço da promoção nos N primeiros ciclos de quem entrou nela; depois, o normal). Fica guardado para o painel
// da Área do dono e, quando aparece algo fora do prometido, o dono recebe um aviso no celular (cada situação uma vez).
const AUD_POR_VEZ = 6;
const PERTO = "(a.status = 'ativa' AND EXISTS (SELECT 1 FROM planos pl WHERE pl.aparelho = a.aparelho AND pl.ate BETWEEN ? AND ?))";
const brlS = v => 'R$ ' + Number(v || 0).toFixed(2).replace('.', ',');
const diaS = d => /^\d{4}-\d{2}-\d{2}/.test(String(d || '')) ? `${d.slice(8, 10)}/${d.slice(5, 7)}/${d.slice(0, 4)}` : '-';
const esperadoDe = (a, prod, i) => a.promo > 0 && i < a.promo && a.valor ? Number(a.valor) : prod.valor;
async function auditarUma(env, a) {
  const prod = PRODUTOS[a.produto]; if (!prod) return null;
  const out = { alertas: [], asaas: null, valorAsaas: null, proxima: null, proximaValor: null, esperadoProx: null, pagas: 0, aVencer: [] };
  if (!a.assinatura) { if (a.status === 'ativa') out.alertas.push({ k: 'sem-id', t: 'sem o número da assinatura do Asaas (não dá para conferir nem cancelar daqui)' }); return out; }
  const s = await asaas(env, '/subscriptions/' + encodeURIComponent(a.assinatura));
  if (s.status !== 200 || !s.j || !s.j.id) { out.alertas.push({ k: 'nao-achou', t: 'assinatura não achada no Asaas' }); return out; }
  const pg = await asaas(env, '/subscriptions/' + encodeURIComponent(a.assinatura) + '/payments?limit=50');
  const lista = (pg.j && pg.j.data) || [], porDia = (x, y) => String(x.dueDate).localeCompare(String(y.dueDate));
  const pagas = lista.filter(p => ['CONFIRMED', 'RECEIVED', 'RECEIVED_IN_CASH'].includes(p.status)).sort(porDia);
  const pend = lista.filter(p => ['PENDING', 'OVERDUE', 'AWAITING_RISK_ANALYSIS'].includes(p.status)).sort(porDia);
  const ativa = s.j.status === 'ACTIVE' && !s.j.deleted;
  out.asaas = s.j.deleted ? 'APAGADA' : String(s.j.status || ''); out.valorAsaas = Number(s.j.value); out.pagas = pagas.length;
  pagas.forEach((p, i) => { const e = esperadoDe(a, prod, i); if (Math.abs(Number(p.value) - e) > .005) out.alertas.push({ k: Number(p.value) > e ? 'cobrou-a-mais' : 'cobrou-a-menos', t: `${i + 1}ª cobrança paga: ${brlS(p.value)} (o prometido: ${brlS(e)})` }); });
  if (ativa) {
    // 08/12 (dono): a cobrança venceu sem pagar (o cartão não passou) e no jogo a assinatura segue ativa
    pend.filter(p => p.status === 'OVERDUE').forEach(p => out.alertas.push({ k: 'vencida', d: p.dueDate, v: Number(p.value), t: `cobrança de ${diaS(p.dueDate)} (${brlS(p.value)}) vencida no Asaas: o cartão não passou` }));
    pend.forEach((p, k) => { const e = esperadoDe(a, prod, pagas.length + k); out.aVencer.push({ d: p.dueDate, v: Number(p.value), e });
      if (Math.abs(Number(p.value) - e) > .005) out.alertas.push({ k: Number(p.value) > e ? 'vai-cobrar-a-mais' : 'vai-cobrar-a-menos', t: `cobrança de ${diaS(p.dueDate)}: ${brlS(p.value)} (o certo: ${brlS(e)})` }); });
    const eProx = esperadoDe(a, prod, pagas.length + pend.length);
    out.proxima = s.j.nextDueDate || null; out.proximaValor = Number(s.j.value); out.esperadoProx = eProx;
    // a próxima que o Asaas ainda vai gerar: a mais, sempre; a menos, só depois da promoção (o valor muda quando a última da promoção é paga)
    if (Math.abs(Number(s.j.value) - eProx) > .005 && (Number(s.j.value) > eProx || !(a.promo > 0) || a.pagos >= a.promo)) out.alertas.push({ k: Number(s.j.value) > eProx ? 'vai-cobrar-a-mais' : 'vai-cobrar-a-menos', t: `cobrança de ${diaS(s.j.nextDueDate)}: ${brlS(s.j.value)} (o certo: ${brlS(eProx)})${a.reajuste_erro ? ' · o Asaas não deixou mudar: ' + a.reajuste_erro : ''}` });
    if (a.status === 'cancelada') {
      // o sócio pediu para cancelar e o Asaas continua ativo: cancela de novo
      let ok = false; try { const r = await asaas(env, '/subscriptions/' + encodeURIComponent(a.assinatura), 'DELETE'); ok = r.status === 200 || !!(r.j && r.j.deleted); } catch (e) {}
      out.alertas.push({ k: ok ? 'recancelada' : 'cancelada-ativa', t: ok ? 'estava cancelada no jogo e ainda ativa no Asaas: cancelada de novo agora' : 'cancelada no jogo, mas ATIVA no Asaas (não deu para cancelar de novo)' });
    } else if (a.status !== 'ativa') out.alertas.push({ k: 'cancelada-ativa', t: `no jogo está "${a.status}", mas ATIVA no Asaas` });
  } else if (a.status === 'ativa') out.alertas.push({ k: 'parada-no-asaas', t: `ativa no jogo, mas ${out.asaas} no Asaas (não vai renovar)` });
  return out;
}
export async function auditarAssinaturas(env, quantas) {
  if (!env.ASAAS_API_KEY) return 0;
  const agora = Date.now(), lim = quantas || AUD_POR_VEZ;
  const { results } = await env.DB.prepare(`SELECT a.*, u.alertas AS aud_alertas, u.em AS aud_em FROM assinaturas a LEFT JOIN assinaturas_auditoria u ON u.pedido = a.pedido
      WHERE a.aparelho NOT LIKE 'teste-%' AND (a.status = 'ativa' OR (a.status = 'cancelada' AND COALESCE(a.cancelada_em, 0) > ?) OR (a.status = 'desistiu' AND a.assinatura IS NOT NULL AND a.criado_em > ?))
      AND (u.em IS NULL OR u.em < ? OR (u.em < ? AND ${PERTO})) ORDER BY ${PERTO} DESC, COALESCE(u.em, 0) LIMIT ?`)
    .bind(agora - 45 * DIA, agora - 45 * DIA, quantas ? agora - 60000 : agora - 20 * 3600000, agora - 2 * 3600000, agora - 3 * DIA, agora + 30 * 3600000, agora - 3 * DIA, agora + 30 * 3600000, lim).all();   // 23/12: o tempo está acabando: na frente
  const n = await conferirLista(env, results || []);
  // o aviso no celular do dono: o resumo dos alertas de agora (cada combinação nova uma vez)
  try {
    const { results: al } = await env.DB.prepare("SELECT u.alertas FROM assinaturas_auditoria u JOIN assinaturas a ON a.pedido = u.pedido WHERE u.alertas <> '[]' AND a.aparelho NOT LIKE 'teste-%'").all();
    const tipos = {};
    for (const x of al || []) { try { for (const y of JSON.parse(x.alertas)) if (y.k !== 'sem-resposta') tipos[y.k] = (tipos[y.k] || 0) + 1; } catch (e) {} }   // 08/12: a 1ª falha de resposta não avisa
    const dup = await env.DB.prepare("SELECT COUNT(*) AS n FROM (SELECT aparelho FROM assinaturas WHERE status = 'ativa' AND aparelho NOT LIKE 'teste-%' GROUP BY aparelho HAVING COUNT(*) > 1)").first();
    if (dup && dup.n) tipos.duplicada = dup.n;
    const ks = Object.keys(tipos).sort();
    if (ks.length) {
      const NOME = { 'cobrou-a-mais': 'cobrada a mais', 'vai-cobrar-a-mais': 'vai cobrar a mais', 'cancelada-ativa': 'cancelada no jogo e ativa no Asaas', duplicada: 'sócio com 2 assinaturas ativas',
        'cobrou-a-menos': 'cobrada a menos', 'vai-cobrar-a-menos': 'vai cobrar a menos (fica no preço da promoção)', 'parada-no-asaas': 'parada no Asaas', 'sem-id': 'sem o número do Asaas', 'nao-achou': 'não achada no Asaas', vencida: 'com cobrança vencida (o cartão não passou)', recancelada: 'cancelada de novo' };
      const grave = ks.some(k => ['cobrou-a-mais', 'vai-cobrar-a-mais', 'cancelada-ativa', 'duplicada'].includes(k));
      await avisarDono(env, 'assin:' + ks.map(k => k + tipos[k]).join(','), grave ? '🚨 Assinaturas: risco de cobrar errado' : '⚠️ Assinaturas fora do prometido',
        ks.map(k => `${tipos[k]} ${NOME[k] || k}`).join(' · ') + '. Veja na Área do dono › Assinaturas.', '/?abrir=dono');
    }
  } catch (e) {}
  return n;
}
// confere cada assinatura da lista no Asaas e guarda o resultado (o laço da rotina; 23/12: também serve para uma só)
async function conferirLista(env, lista) {
  let n = 0;
  for (const a of lista) {
    let o = null; try { o = await auditarUma(env, a); } catch (e) {}
    if (!o) continue;
    // 08/12 (dono): o Asaas às vezes não responde e a assinatura aparecia como "não achada" (alarme falso, que ainda escondia
    // o alerta de verdade). Na 1ª falha fica a conferência de antes, com a nota, e confere de novo na próxima rodada; só na
    // 2ª falha seguida vira "não achada no Asaas".
    if (o.alertas.length === 1 && o.alertas[0].k === 'nao-achou') {
      let antes = []; try { antes = JSON.parse(a.aud_alertas || '[]'); } catch (e) {}
      if (!antes.some(x => x.k === 'sem-resposta' || x.k === 'nao-achou')) {
        const nota = antes.concat([{ k: 'sem-resposta', t: 'o Asaas não respondeu na última conferência; confere de novo na próxima rodada' }]), volta = Date.now() - 20 * 3600000 - 60000;
        if (a.aud_em) await env.DB.prepare('UPDATE assinaturas_auditoria SET alertas = ?, em = ? WHERE pedido = ?').bind(JSON.stringify(nota), volta, a.pedido).run();
        else await env.DB.prepare('INSERT INTO assinaturas_auditoria (pedido, em, alertas) VALUES (?, ?, ?) ON CONFLICT (pedido) DO NOTHING').bind(a.pedido, volta, JSON.stringify(nota)).run();
        n++; continue;
      }
    }
    await env.DB.prepare(`INSERT INTO assinaturas_auditoria (pedido, em, alertas, asaas, valor_asaas, proxima, proxima_valor, esperado_prox, pagas, a_vencer) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT (pedido) DO UPDATE SET em = excluded.em, alertas = excluded.alertas, asaas = excluded.asaas, valor_asaas = excluded.valor_asaas, proxima = excluded.proxima,
      proxima_valor = excluded.proxima_valor, esperado_prox = excluded.esperado_prox, pagas = excluded.pagas, a_vencer = excluded.a_vencer`)
      .bind(a.pedido, Date.now(), JSON.stringify(o.alertas), o.asaas, o.valorAsaas, o.proxima, o.proximaValor, o.esperadoProx, o.pagas, JSON.stringify(o.aVencer)).run();
    n++;
  }
  return n;
}
// GET /dono/assinaturas (?conferir=1: confere agora até 12) -> cada assinatura com a última conferência no Asaas
export async function donoAssinaturas(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  const url = new URL(req.url);
  if (url.searchParams.get('conferir')) { try { await auditarAssinaturas(env, 12); } catch (e) {} }
  const { results } = await env.DB.prepare(`SELECT a.pedido, a.aparelho, a.produto, a.status, a.valor, a.promo, a.pagos, a.criado_em, a.pago_em, a.cancelada_em, a.reajustada, a.reajuste_erro,
      (SELECT nome FROM jogadores_nome WHERE aparelho = a.aparelho) AS nome, (SELECT ate FROM planos WHERE aparelho = a.aparelho) AS ate,
      u.em AS conferida, u.alertas, u.asaas, u.valor_asaas, u.proxima, u.proxima_valor, u.esperado_prox, u.pagas AS pagas_asaas, u.a_vencer
      FROM assinaturas a LEFT JOIN assinaturas_auditoria u ON u.pedido = a.pedido
      WHERE a.aparelho NOT LIKE 'teste-%' AND (a.status IN ('ativa', 'cancelada') OR a.assinatura IS NOT NULL) ORDER BY (a.status = 'ativa') DESC, a.criado_em DESC LIMIT 200`).all();
  const nAtivas = {}; for (const r of results || []) if (r.status === 'ativa') nAtivas[r.aparelho] = (nAtivas[r.aparelho] || 0) + 1;
  const lista = (results || []).map(r => {
    let alertas = []; try { alertas = JSON.parse(r.alertas || '[]'); } catch (e) {}
    if (r.status === 'ativa' && nAtivas[r.aparelho] > 1) alertas.push({ k: 'duplicada', t: 'este sócio tem mais de uma assinatura ativa' });
    let aVencer = []; try { aVencer = JSON.parse(r.a_vencer || '[]'); } catch (e) {}
    const prod = PRODUTOS[r.produto] || {};
    return { produto: r.produto, nome: r.nome || null, status: r.status, valor: r.valor, normal: prod.valor || null, promo: r.promo, pagos: r.pagos, criada: r.criado_em, paga: r.pago_em,
      cancelada: r.cancelada_em, ate: r.ate, reajustada: r.reajustada, reajusteErro: r.reajuste_erro, conferida: r.conferida, asaas: r.asaas, valorAsaas: r.valor_asaas,
      proxima: r.proxima, proximaValor: r.proxima_valor, esperadoProx: r.esperado_prox, pagasAsaas: r.pagas_asaas, aVencer, alertas };
  });
  return h.json({ lista, ligado: !!env.ASAAS_API_KEY }, 200, origin);
}
// Na rotina: as assinaturas que já passaram da promoção e ainda não mudaram de valor (poucas por vez)
export async function reajustesPendentes(env) {
  if (!env.ASAAS_API_KEY) return 0;
  const { results } = await env.DB.prepare("SELECT pedido FROM assinaturas WHERE status = 'ativa' AND promo > 0 AND pagos >= promo AND reajustada IS NULL AND (reajuste_tentado IS NULL OR reajuste_tentado < ?) LIMIT 10")
    .bind(Date.now() - 6 * 3600000).all();
  let n = 0;
  for (const x of results || []) if (await reajustar(env, x.pedido)) n++;
  return n;
}
// POST /plano/cancelar {aparelho} -> cancela a renovação no Asaas; o tempo já pago vale até o fim
export async function cancelarAssinatura(req, env, origin, h) {
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!idOk(b.aparelho)) return h.json({ erro: 'aparelho' }, 400, origin);
  const a = await env.DB.prepare("SELECT * FROM assinaturas WHERE aparelho = ? AND status = 'ativa' ORDER BY criado_em DESC LIMIT 1").bind(b.aparelho).first();
  if (!a) return h.json(Object.assign({ erro: 'sem-assinatura' }, await contaDe(env, b.aparelho)), 404, origin);
  const id = a.assinatura || await ligarAssinatura(env, a.pedido);
  if (!id) return h.json({ erro: 'asaas', detalhe: 'assinatura não encontrada' }, 502, origin);
  const r = await asaas(env, '/subscriptions/' + encodeURIComponent(id), 'DELETE');
  if (!(r.status === 200 || r.status === 404 || (r.j && r.j.deleted))) return h.json({ erro: 'asaas', detalhe: 'código ' + r.status }, 502, origin);
  await env.DB.prepare("UPDATE assinaturas SET status = 'cancelada', cancelada_em = ? WHERE pedido = ?").bind(Date.now(), a.pedido).run();
  return h.json(await contaDe(env, b.aparelho), 200, origin);
}
// 23/12 (dono): a última cobrança do cartão que venceu sem passar, pela conferência no Asaas: { dia, valor }. Quem pagou depois
// (a mesma cobrança, o Pix ou outro plano) já tem tempo bem depois do vencimento dela: não conta mais
export function cobrancaFalhou(alertas, ate) {
  let l = []; try { l = JSON.parse(alertas || '[]'); } catch (e) {}
  let u = null;
  for (const x of l) if (x && x.k === 'vencida') {
    const m = /(\d{2})\/(\d{2})\/(\d{4}) \(R\$ ([\d.,]+)\)/.exec(x.t || ''), dia = x.d || (m && `${m[3]}-${m[2]}-${m[1]}`), valor = x.v || (m && Number(m[4].replace(',', '.'))) || null;
    if (dia && (!u || dia > u.dia)) u = { dia: String(dia).slice(0, 10), valor };
  }
  return u && ate && ate < Date.parse(u.dia + 'T12:00:00Z') + 12 * DIA ? u : null;
}
// quem abre o app com o tempo do cartão acabando (ou acabado há pouco): confere a cobrança na hora, no máximo uma vez por hora
async function conferirCartao(env, aparelho) {
  if (!env.ASAAS_API_KEY) return;
  const agora = Date.now();
  try {
    const a = await env.DB.prepare(`SELECT a.*, u.alertas AS aud_alertas, u.em AS aud_em FROM assinaturas a JOIN planos p ON p.aparelho = a.aparelho LEFT JOIN assinaturas_auditoria u ON u.pedido = a.pedido
      WHERE a.aparelho = ? AND a.status = 'ativa' AND a.assinatura IS NOT NULL AND p.ate BETWEEN ? AND ? AND (u.em IS NULL OR u.em < ?) ORDER BY a.criado_em DESC LIMIT 1`)
      .bind(aparelho, agora - 5 * DIA, agora + 30 * 3600000, agora - 3600000).first();
    if (a) await conferirLista(env, [a]);
  } catch (e) {}
}
// Assinatura que renova: qual plano, quanto é a próxima cobrança e quantas ainda têm o preço da promoção (null = não renova)
async function renovaDe(env, aparelho) {
  try {
    const a = await env.DB.prepare(`SELECT a.produto, a.valor, a.promo, a.pagos, u.alertas, (SELECT ate FROM planos p WHERE p.aparelho = a.aparelho) AS ate FROM assinaturas a
      LEFT JOIN assinaturas_auditoria u ON u.pedido = a.pedido WHERE a.aparelho = ? AND a.status = 'ativa' ORDER BY a.criado_em DESC LIMIT 1`).bind(aparelho).first();
    if (!a) return null;
    const prod = PRODUTOS[a.produto] || PRODUTOS.apm, falta = Math.max(0, (a.promo || 0) - (a.pagos || 0));
    const falhou = cobrancaFalhou(a.alertas, a.ate);   // 23/12
    return { produto: a.produto, ciclo: prod.recorrente, proxima: falta > 0 ? (a.valor || prod.valor) : prod.valor, normal: prod.valor, promoFalta: falta, ...(falhou ? { falhou } : {}) };
  } catch (e) { return null; }
}

// POST /dono/pagamentos/:id/devolver -> o dono devolveu o dinheiro no Asaas: tira o selo de doador e os dias de plano desse pagamento
export async function donoDevolver(req, env, origin, h, id) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  const p = await env.DB.prepare('SELECT id, aparelho, produto, status, valor FROM pedidos WHERE id = ?').bind(id).first();
  if (!p) return h.json({ erro: 'nao-encontrado' }, 404, origin);
  if (p.status !== 'pago') return h.json({ erro: 'nao-pago', status: p.status }, 409, origin);
  await env.DB.prepare("UPDATE pedidos SET status = 'devolvido' WHERE id = ?").bind(id).run();
  try { await amigoDesfaz(env, id); } catch (e) {}   // 31/12: os 7 dias dos dois
  const prod = produtoDoPedido(p.produto, p.valor) || {}, dias = prod.dias || prod.brinde || 0;
  if (dias && p.aparelho) {
    const pl = await planoDe(env, p.aparelho);
    if (pl && pl.ate) await env.DB.prepare('UPDATE planos SET ate = ? WHERE aparelho = ?').bind(Math.max(0, pl.ate - dias * DIA), p.aparelho).run();
  }
  return h.json({ ok: true }, 200, origin);
}

// GET /vivo/resumo/<código> -> 24/12: para o widget do dono, só totais: vendas pagas (hoje, ontem e no mês, dia de Manaus) e quantos aparelhos estão numa partida agora.
// Nada de quem pagou, de aparelho ou de produto. O código não fica aqui: só o sha256 dele; sem o código certo, responde como endereço que não existe.
const CODIGO_WIDGET = '08d53343dfdbcd8f653bb3f7a26ce83f477bd32eddd8ce9e031341f097377cbb';
export async function resumoWidget(env, codigo, origin, h) {
  if (!/^[0-9a-f]{32}$/.test(codigo) || (await h.sha256(codigo)) !== CODIGO_WIDGET) return h.json({ erro: 'nao-encontrado' }, 404, origin);
  const d = new Date(Date.now() - 4 * 3600000), dia = d.toISOString().slice(0, 10), hoje = Date.parse(dia + 'T04:00:00Z'), ontem = hoje - DIA, mes = Date.parse(dia.slice(0, 8) + '01T04:00:00Z');
  const { results } = await env.DB.prepare("SELECT valor, pago_em FROM pedidos WHERE status = 'pago' AND pago_em >= ?").bind(Math.min(ontem, mes)).all();
  const soma = (de, ate) => { const l = (results || []).filter(x => x.pago_em >= de && x.pago_em < ate); return { n: l.length, total: Math.round(100 * l.reduce((s, x) => s + (Number(x.valor) || 0), 0)) / 100 }; };
  let j = null;   // quem está com o app aberto (a mesma conta do "No app agora") e, desses, quem está numa partida (últimos 2 minutos); o offline só aparece com o aparelho na internet
  try { j = await env.DB.prepare("SELECT COUNT(*) AS app, COALESCE(SUM(tela = 'game' AND modo = 'off'), 0) AS offline, COALESCE(SUM(tela = 'game' AND modo = 'on'), 0) AS online FROM presenca WHERE visto_em > ? AND aparelho NOT LIKE 'teste-publicacao-%'").bind(Date.now() - 120000).first(); } catch (e) {}
  return h.json({ dia, app: (j && j.app) || 0, jogando: { online: (j && j.online) || 0, offline: (j && j.offline) || 0 }, hoje: soma(hoje, Infinity), ontem: soma(ontem, hoje), mes: soma(mes, Infinity) }, 200, origin);
}

// GET /dono/pagamentos -> resumo para a Área do dono (sem dados de quem pagou)
export async function donoPagamentos(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  const d = new Date(Date.now() - 4 * 3600000); const inicioMes = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), 1) + 4 * 3600000;   // meia-noite em Manaus; 29/12: e o mês de Manaus (das 20h à meia-noite do último dia já virava o mês seguinte e zerava)
  const mes = await env.DB.prepare("SELECT COUNT(*) AS n, COALESCE(SUM(valor), 0) AS soma FROM pedidos WHERE status = 'pago' AND pago_em >= ?").bind(inicioMes).first();
  const tudo = await env.DB.prepare("SELECT COUNT(*) AS n, COALESCE(SUM(valor), 0) AS soma FROM pedidos WHERE status = 'pago'").first();
  const ativos = await contarSocios(env, Date.now());   // 08/12: a mesma conta de todos os painéis (pessoas)
  const { results } = await env.DB.prepare("SELECT id, produto, valor, pago_em, status FROM pedidos WHERE status IN ('pago', 'devolvido') ORDER BY pago_em DESC LIMIT 20").all();
  // 28/10: assinaturas ativas e as que passaram da promoção sem conseguir mudar o valor no Asaas (com o último erro)
  let assin = null;
  try {
    const at = await env.DB.prepare("SELECT COUNT(*) AS n FROM assinaturas WHERE status = 'ativa' AND aparelho NOT LIKE 'teste-publicacao-%'").first();
    const pend = await env.DB.prepare("SELECT COUNT(*) AS n, MAX(reajuste_erro) AS erro FROM assinaturas WHERE status = 'ativa' AND promo > 0 AND pagos >= promo AND reajustada IS NULL").first();
    assin = { ativas: (at && at.n) || 0, reajustePendente: (pend && pend.n) || 0, reajusteErro: (pend && pend.erro) || null };
  } catch (e) {}
  return h.json({ mes, tudo, planosAtivos: ativos.pessoas, socios: ativos, ultimos: results || [], ligado: !!env.ASAAS_API_KEY, assinaturas: assin }, 200, origin);
}

// 3.41 (pedido do dono): quem apoia — plano ativo até quando, quanto já apoiou, quantas vezes e quando foi o último apoio.
// O apelido e o avatar vêm do último lugar em que a pessoa apareceu (no app, na mesa online ou no ranking).
export async function donoApoiadores(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  const agora = Date.now();
  const { results } = await env.DB.prepare(`SELECT a.aparelho,
      (SELECT ate FROM planos p WHERE p.aparelho = a.aparelho) AS ate,
      (SELECT desde FROM planos p WHERE p.aparelho = a.aparelho) AS desde,
      (SELECT codigo FROM planos p WHERE p.aparelho = a.aparelho) AS codigo,
      COALESCE((SELECT SUM(valor) FROM pedidos d WHERE d.aparelho = a.aparelho AND d.status = 'pago'), 0) AS total,
      (SELECT COUNT(*) FROM pedidos d WHERE d.aparelho = a.aparelho AND d.status = 'pago') AS n,
      (SELECT MAX(pago_em) FROM pedidos d WHERE d.aparelho = a.aparelho AND d.status = 'pago') AS ultimo,
      (SELECT 1 FROM cortesias c WHERE c.aparelho = a.aparelho) AS cortesia,
      (SELECT 1 FROM presentes_dono g WHERE g.aparelho = a.aparelho AND g.tirado IS NULL AND g.ate = (SELECT ate FROM planos p WHERE p.aparelho = a.aparelho) AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago')) AS presente,   -- 17/11
      (SELECT 1 FROM planos p WHERE p.aparelho = a.aparelho AND ${PRESENTE_SQL('p', agora)}) AS natal,   -- 31/12: já foi sócio, não renovou e está com o presente de fim de ano
      (SELECT 1 FROM assinaturas s WHERE s.aparelho = a.aparelho AND s.status = 'ativa') AS renova,
      COALESCE((SELECT nome FROM presenca WHERE aparelho = a.aparelho AND nome IS NOT NULL), (SELECT nome FROM jogadores_vistos WHERE aparelho = a.aparelho),
        (SELECT nome FROM ranking WHERE aparelho = a.aparelho ORDER BY atualizado DESC LIMIT 1)) AS nome,
      COALESCE((SELECT av FROM presenca WHERE aparelho = a.aparelho AND av IS NOT NULL), (SELECT av FROM jogadores_vistos WHERE aparelho = a.aparelho),
        (SELECT av FROM ranking WHERE aparelho = a.aparelho ORDER BY atualizado DESC LIMIT 1)) AS av
    FROM (SELECT aparelho FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL AND aparelho <> '' UNION SELECT aparelho FROM planos) a
    -- 21/12: quem só tem o presente de fim de ano fica fora daqui (está no quadro do presente)
    WHERE NOT (EXISTS (SELECT 1 FROM natal_presente np JOIN planos pn ON pn.aparelho = np.aparelho AND pn.ate = np.ate WHERE np.aparelho = a.aparelho) AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = a.aparelho AND d.status = 'pago'))
    ORDER BY COALESCE(ultimo, desde) DESC LIMIT 2000`).all();
  // 08/12 (dono): o número do topo vem da conta única (antes saía só das 300 linhas mais recentes da lista)
  const soc = await contarSocios(env, agora);
  let cort = 0; try { const c = await env.DB.prepare('SELECT COUNT(*) AS n FROM planos WHERE ate > ? AND aparelho IN (SELECT aparelho FROM cortesias)').bind(agora).first(); cort = (c && c.n) || 0; } catch (e) {}
  // 22/12 (conferência do dono): cada linha diz a que pessoa pertence (grupo), os apelidos que o aparelho já usou e, se o plano
  // acabou, se a pessoa segue sócia em outro código (pagou de novo em outro aparelho): essa não "deixou de renovar"
  const lista = results || [];
  let G = null; try { G = await grupos(env); } catch (e) {}
  const num = new Map(), grupoDe = r => (G && G.ap.get(r.aparelho)) || r.codigo || r.aparelho;
  for (const r of lista) { const k = grupoDe(r); if (!num.has(k)) num.set(k, num.size + 1); r.grupo = num.get(k); }
  const pagando = r => r.ate > agora && !r.cortesia && !r.presente && !r.natal, parou = r => !(r.ate > agora) || !!r.natal;
  const porGrupo = new Map(); for (const r of lista) { if (!porGrupo.has(r.grupo)) porGrupo.set(r.grupo, []); porGrupo.get(r.grupo).push(r); }
  for (const r of lista) {
    const outros = porGrupo.get(r.grupo).filter(x => x !== r);
    if (outros.length) r.junto = [...new Set(outros.map(x => x.nome || 'Sem apelido'))].slice(0, 3);
    if (parou(r) && outros.some(pagando)) r.renovou = 1;
    const ap = (G && G.nomes.get(r.aparelho)) || [];
    const antes = ap.filter(n => n && n !== r.nome); if (antes.length) r.antes = antes.slice(0, 4);
    delete r.aparelho;   // o código do aparelho não precisa ir para a tela
  }
  const naoRenovaram = new Set(lista.filter(r => r.n > 0 && parou(r) && !r.cortesia && !r.renovou).map(r => r.grupo)).size;
  return h.json({ lista, agora, contagem: { ativos: soc.pessoas, codigos: soc.codigos, aparelhos: soc.aparelhos, jaPagaram: await jaPagaram(env), cortesias: cort, naoRenovaram,
    pagadores: G ? { conhecidos: G.conhecidos, total: G.total } : null } }, 200, origin);
}

// ===== 17/11 (pedido do dono): presentes do administrador =====
// O dono busca o jogador pelo apelido e dá: jogar sem limite até a meia-noite (hoje), 7, 30 ou 365 dias de sócio, ou sócio
// para sempre (cortesia). Usa o mesmo plano de quem paga (o jogo inteiro já sabe tratar), fica anotado em presentes_dono
// com o "até" de antes (para desfazer) e não entra na conta de sócios pagantes. O jogador recebe um aviso no celular.
const PRESENTE = { hoje: 0, d7: 7, d30: 30, d365: 365, vitalicio: 3650 };
const PRESENTE_AVISO = {
  hoje: ['Presente pra você!', 'Hoje você joga sem limite até a meia-noite. Aproveita.'],
  d7: ['Você ganhou 7 dias de sócio!', 'Partidas sem limite e todas as vantagens do Sócio da Calçada por 7 dias. Aproveita.'],
  d30: ['Você ganhou 30 dias de sócio!', 'Partidas sem limite e todas as vantagens do Sócio da Calçada por 30 dias. Aproveita.'],
  d365: ['Você ganhou 1 ano de sócio!', 'Partidas sem limite e todas as vantagens do Sócio da Calçada por 1 ano. Aproveita.'],
  vitalicio: ['Agora você é sócio para sempre!', 'Partidas sem limite e todas as vantagens do Sócio da Calçada, para sempre. Obrigado por fazer parte.']
};
const fimDoDiaManaus = t => { const d = new Date(t - 4 * 3600000); return Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate() + 1) + 4 * 3600000; };
// GET /dono/presente/buscar?q=apelido: quem usou esse apelido (no app agora, na mesa online ou no ranking), com o plano
export async function donoPresenteBuscar(req, env, origin, h, url) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  const q = String(url.searchParams.get('q') || '').trim().toLowerCase().replace(/[%_]/g, '').slice(0, 30);
  if (q.length < 2) return h.json({ lista: [], agora: Date.now() }, 200, origin);
  const { results } = await env.DB.prepare(`SELECT x.aparelho, x.nome, x.av, MAX(x.visto) AS visto,
      (SELECT ate FROM planos p WHERE p.aparelho = x.aparelho) AS ate,
      (SELECT 1 FROM cortesias c WHERE c.aparelho = x.aparelho) AS cortesia,
      (SELECT COUNT(*) FROM pedidos d WHERE d.aparelho = x.aparelho AND d.status = 'pago') AS pagos,
      (SELECT g.tipo FROM presentes_dono g JOIN planos p ON p.aparelho = g.aparelho AND p.ate = g.ate WHERE g.aparelho = x.aparelho AND g.tirado IS NULL ORDER BY g.em DESC LIMIT 1) AS presente
    FROM (SELECT aparelho, nome, av, visto_em AS visto FROM presenca WHERE lower(nome) LIKE ?1
      UNION ALL SELECT aparelho, nome, av, visto_em AS visto FROM jogadores_vistos WHERE lower(nome) LIKE ?1
      UNION ALL SELECT aparelho, nome, av, atualizado AS visto FROM ranking WHERE lower(nome) LIKE ?1) x
    WHERE x.aparelho NOT LIKE 'teste-%' GROUP BY x.aparelho ORDER BY visto DESC LIMIT 15`).bind('%' + q + '%').all();
  return h.json({ lista: results || [], agora: Date.now() }, 200, origin);
}
// POST /dono/presente {aparelho, tipo}
export async function donoPresentear(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  const tipo = String((b && b.tipo) || '');
  if (!idOk(b && b.aparelho) || !(tipo in PRESENTE)) return h.json({ erro: 'dados' }, 400, origin);
  const agora = Date.now(), p = await planoDe(env, b.aparelho), atual = (p && p.ate) || 0;
  const ate = tipo === 'hoje' ? fimDoDiaManaus(agora) : Math.max(agora, atual) + PRESENTE[tipo] * DIA;
  if (ate <= atual) return h.json({ ok: true, nada: true, ate: atual }, 200, origin);   // já tem mais tempo de sócio que isso
  let cortesiaNova = 0;
  if (tipo === 'vitalicio' && !(await cortesiaDe(env, b.aparelho))) {
    await env.DB.prepare('INSERT INTO cortesias (aparelho, nivel, desde) VALUES (?, 1, ?) ON CONFLICT (aparelho) DO NOTHING').bind(b.aparelho, agora).run(); cortesiaNova = 1;
  }
  if (p) await env.DB.prepare('UPDATE planos SET ate = ? WHERE aparelho = ?').bind(ate, b.aparelho).run();
  else await novaConta(env, b.aparelho, ate);
  try { await casaAoLigar(env, b.aparelho, p && p.ate, agora); } catch (e) {}
  try { await liberarQuemPagou(env, b.aparelho); } catch (e) {}   // bloqueado por burlar o limite grátis: virou sócio, desbloqueia
  await env.DB.prepare('INSERT INTO presentes_dono (aparelho, tipo, ate_antes, ate, cortesia_nova, em) VALUES (?, ?, ?, ?, ?, ?)').bind(b.aparelho, tipo, p ? p.ate : null, ate, cortesiaNova, agora).run();
  await avisarPresente(env, b.aparelho, tipo);
  return h.json({ ok: true, ate }, 200, origin);
}
// POST /dono/presente/tirar {aparelho}: desfaz o último presente (o plano volta ao "até" de antes, se ninguém mexeu depois)
export async function donoPresenteTirar(req, env, origin, h) {
  if (!(await h.ehDono(req, env))) return h.json({ erro: 'nao-autorizado' }, 401, origin);
  let b; try { b = await req.json(); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!idOk(b && b.aparelho)) return h.json({ erro: 'dados' }, 400, origin);
  const g = await env.DB.prepare('SELECT id, ate_antes, ate, cortesia_nova FROM presentes_dono WHERE aparelho = ? AND tirado IS NULL ORDER BY em DESC LIMIT 1').bind(b.aparelho).first();
  if (!g) return h.json({ erro: 'nao-existe' }, 404, origin);
  const p = await planoDe(env, b.aparelho);
  if (p && p.ate === g.ate) await env.DB.prepare('UPDATE planos SET ate = ? WHERE aparelho = ?').bind(g.ate_antes || 0, b.aparelho).run();
  if (g.cortesia_nova) await env.DB.prepare('DELETE FROM cortesias WHERE aparelho = ?').bind(b.aparelho).run();
  await env.DB.prepare('UPDATE presentes_dono SET tirado = ? WHERE id = ?').bind(Date.now(), g.id).run();
  return h.json({ ok: true }, 200, origin);
}
async function avisarPresente(env, aparelho, tipo) {
  if (!env.VAPID_PRIVATE_JWK || !env.VAPID_PUBLIC) return;
  try {
    const { results } = await env.DB.prepare('SELECT DISTINCT a.id, a.endpoint, a.p256dh, a.auth FROM avisos a JOIN avisos_id i ON i.endpoint = a.endpoint WHERE i.aparelho = ? LIMIT 5').bind(aparelho).all();
    const [titulo, texto] = PRESENTE_AVISO[tipo];
    for (const s of results || []) {
      let r = 0; try { r = await enviarPush(s, { titulo, texto, url: '/?abrir=presente' }, env); } catch (e) {}
      if (r === 404 || r === 410) { try { await env.DB.prepare('DELETE FROM avisos WHERE id = ?').bind(s.id).run(); await env.DB.prepare('DELETE FROM avisos_id WHERE endpoint = ?').bind(s.endpoint).run(); } catch (e) {} }
    }
  } catch (e) {}
}

// 08/12: o número da carteira, gravado (veja acima). Se a tabela ainda está vazia, grava de uma vez o número que cada conta já
// mostrava (a mesma conta de antes); depois, conta nova recebe o maior número + 1. Se algo falhar, volta para a conta antiga.
async function numeroDoSocio(env, codigo, desde) {
  const ja = async () => { const r = await env.DB.prepare('SELECT numero FROM socio_numeros WHERE codigo = ?').bind(codigo).first(); return r ? r.numero : null; };
  try {
    let n = await ja(); if (n) return n;
    const t = await env.DB.prepare('SELECT COUNT(*) AS n FROM socio_numeros').first();
    if (!t || !t.n) {
      await env.DB.prepare('INSERT OR IGNORE INTO socio_numeros (codigo, numero, desde) SELECT codigo, ROW_NUMBER() OVER (ORDER BY d, codigo), d FROM (SELECT codigo, MIN(desde) AS d FROM planos WHERE ate > 0 GROUP BY codigo)').run();
      n = await ja(); if (n) return n;
    }
    for (let k = 0; k < 3; k++) {
      await env.DB.prepare('INSERT OR IGNORE INTO socio_numeros (codigo, numero, desde) SELECT ?, COALESCE(MAX(numero), 0) + 1, ? FROM socio_numeros').bind(codigo, desde).run();
      n = await ja(); if (n) return n;
    }
  } catch (e) {}
  const r = await env.DB.prepare('SELECT COUNT(*) AS n FROM (SELECT codigo, MIN(desde) AS d FROM planos WHERE ate > 0 GROUP BY codigo) WHERE d < ? OR (d = ? AND codigo < ?)').bind(desde, desde, codigo).first();
  return ((r && r.n) || 0) + 1;
}
