// 22/12 (dono: "não sei se quem está como não renovou realmente não renovou ou se mudou o apelido"). A conferência mostrou
// que o jogo contava cada código de sócio como uma pessoa. Quem paga de novo em outro aparelho (pagou no Safari e depois
// instalou o app, trocou de celular ou apagou os dados) sem trazer o código ganhava um código novo: o antigo virava "não
// renovou" e o novo, "primeiro plano" (12 dos 112 "não renovou" de 22/12 eram sócios em outro código).
// Agora cada pagamento guarda QUEM PAGOU no Asaas: o número do cliente e um resumo (hash) do CPF, que nunca é guardado
// nem sai daqui. Os códigos da mesma pessoa viram um grupo, e as contas de sócios (pagantes, entraram e saíram,
// relatório do dia, a lista do painel) contam grupos, não códigos.
// Mesmo CPF não basta sozinho para juntar dois códigos, porque um pai pode pagar o plano de dois filhos com o mesmo CPF.
// Junta quando, além do mesmo pagador, (a) o apelido é o mesmo ou parecido, ou (b) a compra nova veio quando o plano do
// código antigo já tinha acabado (ou faltava uma semana ou menos): é a renovação.
import { nomeChave } from './planos.js';
import { parecidos } from './pessoa.js';

const DIA = 86400000;
const baseAsaas = env => /_hmlg_/.test(env.ASAAS_API_KEY || '') ? 'https://api-sandbox.asaas.com/v3' : 'https://api.asaas.com/v3';
async function asaasGet(env, path) {
  const r = await fetch(baseAsaas(env) + path, { headers: { access_token: env.ASAAS_API_KEY, 'User-Agent': 'dominomanauara-servidor' } });
  return { status: r.status, j: await r.json().catch(() => ({})) };
}
const sha = async t => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))].map(b => b.toString(16).padStart(2, '0')).join('');
const sal = env => (env && (env.SAL_REDE || env.ADMIN_HASH)) || '';

// o resumo da pessoa: CPF (ou CNPJ), senão o e-mail, senão o próprio cliente do Asaas. Só o resumo fica no banco.
export async function resumoPessoa(env, cli, clienteId) {
  const doc = String((cli && cli.cpfCnpj) || '').replace(/\D/g, '');
  const mail = String((cli && cli.email) || '').trim().toLowerCase();
  const base = doc.length >= 11 ? 'd:' + doc : mail.includes('@') ? 'e:' + mail : clienteId ? 'c:' + clienteId : '';
  return base ? (await sha('pessoa|' + base + '|' + sal(env))).slice(0, 24) : null;
}

// guarda quem pagou um pedido (chamado no aviso de pagamento do Asaas e na rotina que completa os antigos)
export async function registrarPagador(env, pedido, cliente, cacheClientes) {
  if (!pedido || !cliente || !env.ASAAS_API_KEY) return null;
  try {
    let cli = cacheClientes && cacheClientes.get(cliente);
    if (cli === undefined) {
      const r = await asaasGet(env, '/customers/' + encodeURIComponent(cliente));
      cli = r.status === 200 ? r.j : null;
      if (cacheClientes) cacheClientes.set(cliente, cli);
    }
    const pessoa = await resumoPessoa(env, cli, cliente);
    await env.DB.prepare(`INSERT INTO pagadores (pedido, cliente, pessoa, em, tentou) VALUES (?, ?, ?, ?, 1)
      ON CONFLICT (pedido) DO UPDATE SET cliente = excluded.cliente, pessoa = COALESCE(excluded.pessoa, pessoa), em = excluded.em, tentou = tentou + 1`)
      .bind(String(pedido), String(cliente), pessoa, Date.now()).run();
    GRUPOS.t = 0;   // as contas refazem os grupos na próxima leitura
    return pessoa;
  } catch (e) { return null; }
}

// Rotina: completa quem pagou nos pedidos antigos (de antes desta versão), poucos por rodada. A cobrança de assinatura
// (checkout "pay:<id>") é lida direto; o checkout avulso é achado na lista de cobranças daquele dia (a conta do Asaas é a
// mesma do alug+, então só vale a cobrança cujo checkoutSession é o deste pedido). Desiste de um pedido depois de 3 tentativas.
export async function completarPagadores(env, lim) {
  if (!env.ASAAS_API_KEY) return 0;
  lim = lim || 40;
  let lista = [];
  try {
    lista = (await env.DB.prepare(`SELECT d.id, d.checkout, d.pago_em FROM pedidos d LEFT JOIN pagadores g ON g.pedido = d.id
      WHERE d.status = 'pago' AND d.checkout IS NOT NULL AND d.aparelho IS NOT NULL AND d.aparelho NOT LIKE 'teste-%'
        AND (g.pedido IS NULL OR (g.pessoa IS NULL AND COALESCE(g.tentou, 0) < 3))
      ORDER BY d.pago_em DESC LIMIT ?`).bind(lim).all()).results || [];
  } catch (e) { return 0; }
  const dias = new Map(), clientes = new Map();
  const diaBR = t => new Date(t - 3 * 3600000).toISOString().slice(0, 10);
  async function cobrancasDoDia(d) {   // o dia do pagamento e os vizinhos (a cobrança pode ter sido criada na véspera)
    if (dias.has(d)) return dias.get(d);
    const t = Date.parse(d + 'T12:00:00Z'), de = diaBR(t - DIA), ate = diaBR(t + DIA), l = [];
    for (let off = 0; off < 500; off += 100) {
      const r = await asaasGet(env, `/payments?dateCreated%5Bge%5D=${de}&dateCreated%5Ble%5D=${ate}&limit=100&offset=${off}`);
      if (r.status !== 200 || !Array.isArray(r.j.data)) break;
      l.push(...r.j.data);
      if (!r.j.hasMore) break;
    }
    dias.set(d, l);
    return l;
  }
  let n = 0;
  for (const p of lista) {
    let cliente = null;
    try {
      const ck = String(p.checkout);
      if (ck.startsWith('pay:')) {
        const r = await asaasGet(env, '/payments/' + encodeURIComponent(ck.slice(4)));
        if (r.status === 200) cliente = r.j.customer || null;
      } else {
        const c = (await cobrancasDoDia(diaBR(p.pago_em || Date.now()))).find(x => x && String(x.checkoutSession || '') === ck);
        if (c) cliente = c.customer || null;
      }
    } catch (e) {}
    if (cliente) { if (await registrarPagador(env, p.id, cliente, clientes)) n++; }
    else { try { await env.DB.prepare('INSERT INTO pagadores (pedido, cliente, pessoa, em, tentou) VALUES (?, NULL, NULL, ?, 1) ON CONFLICT (pedido) DO UPDATE SET tentou = tentou + 1, em = excluded.em').bind(p.id, Date.now()).run(); } catch (e) {} }
  }
  return n;
}

// os apelidos são o mesmo ou parecidos (um começa com o outro, ou começam iguais por 6 letras ou mais e pela maior parte do mais curto)
export function apelidosParecidos(as, bs) {
  for (const a of as) for (const b of bs) {
    if (!a || !b) continue;
    if (a === b && a.length >= 2) return true;   // o mesmo apelido, mesmo curto ("Pv")
    if (Math.min(a.length, b.length) < 3) continue;
    if (parecidos(a, b)) return true;
    let k = 0; while (k < a.length && k < b.length && a[k] === b[k]) k++;
    if (k >= 6 && k >= 0.6 * Math.min(a.length, b.length)) return true;
  }
  return false;
}

// Junta os códigos da mesma pessoa. cods: [{ codigo, ate, primeiro, pessoas: Set, nomes: Set }] -> Map codigo -> grupo
// (o grupo é o código mais antigo dele). Sem pagador conhecido, o código fica sozinho (nunca junta só pelo apelido).
export function agrupar(cods) {
  const pai = new Map(cods.map(c => [c.codigo, c.codigo]));
  const raiz = x => { while (pai.get(x) !== x) { pai.set(x, pai.get(pai.get(x))); x = pai.get(x); } return x; };
  const unir = (a, b) => { const ra = raiz(a), rb = raiz(b); if (ra !== rb) pai.set(rb, ra); };
  const porPessoa = new Map();
  for (const c of cods) for (const p of c.pessoas || []) { if (!porPessoa.has(p)) porPessoa.set(p, []); porPessoa.get(p).push(c); }
  for (const l of porPessoa.values()) {
    if (l.length < 2) continue;
    l.sort((a, b) => (a.primeiro || 0) - (b.primeiro || 0));
    for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) {
      const a = l[i], b = l[j];
      const renovou = a.ate > 0 && (b.primeiro || 0) >= a.ate - 7 * DIA;
      if (renovou || apelidosParecidos(a.nomes || [], b.nomes || [])) unir(a.codigo, b.codigo);
    }
  }
  // o grupo leva o nome do código que pagou primeiro
  const primeiroDe = new Map(), out = new Map();
  for (const c of cods) { const r = raiz(c.codigo), x = primeiroDe.get(r); if (!x || (c.primeiro || 0) < (x.primeiro || 0)) primeiroDe.set(r, c); }
  for (const c of cods) out.set(c.codigo, primeiroDe.get(raiz(c.codigo)).codigo);
  return out;
}

// Os grupos de agora, lidos do banco (guardados por 5 minutos; um pagamento novo refaz). -> { cod: Map codigo -> grupo,
// ap: Map aparelho -> grupo, nomes: Map aparelho -> [apelidos usados] }. Só entram códigos de quem já pagou.
const GRUPOS = { t: 0, dados: null };
export async function grupos(env) {
  if (GRUPOS.dados && Date.now() - GRUPOS.t < 5 * 60000) return GRUPOS.dados;
  const todos = async (q, ...a) => { try { return (await env.DB.prepare(q).bind(...a).all()).results || []; } catch (e) { return []; } };
  const PAGOU = "SELECT aparelho FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL";
  const planos = await todos(`SELECT p.aparelho, p.codigo, p.ate, (SELECT MIN(pago_em) FROM pedidos d WHERE d.aparelho = p.aparelho AND d.status = 'pago') AS primeiro
    FROM planos p WHERE p.aparelho IN (${PAGOU})`);
  const pes = await todos("SELECT DISTINCT d.aparelho, g.pessoa FROM pedidos d JOIN pagadores g ON g.pedido = d.id WHERE d.status = 'pago' AND g.pessoa IS NOT NULL");
  const nm = await todos(`SELECT aparelho, nome FROM apelidos_hist WHERE aparelho IN (${PAGOU})
    UNION SELECT aparelho, nome FROM jogadores_nome WHERE aparelho IN (${PAGOU})
    UNION SELECT aparelho, nome FROM presenca WHERE aparelho IN (${PAGOU})
    UNION SELECT aparelho, nome FROM jogadores_vistos WHERE aparelho IN (${PAGOU})
    UNION SELECT aparelho, nome FROM ranking WHERE aparelho IN (${PAGOU})
    UNION SELECT aparelho, nome FROM calcada WHERE aparelho IN (${PAGOU})`);
  const pessoasDe = new Map(), nomesDe = new Map(), nomesVer = new Map();
  for (const r of pes) { if (!pessoasDe.has(r.aparelho)) pessoasDe.set(r.aparelho, new Set()); pessoasDe.get(r.aparelho).add(r.pessoa); }
  for (const r of nm) {
    const k = nomeChave(r.nome); if (!k) continue;
    if (!nomesDe.has(r.aparelho)) { nomesDe.set(r.aparelho, new Set()); nomesVer.set(r.aparelho, []); }
    if (!nomesDe.get(r.aparelho).has(k)) { nomesDe.get(r.aparelho).add(k); nomesVer.get(r.aparelho).push(String(r.nome).slice(0, 16)); }
  }
  const cods = planos.map(p => ({ codigo: p.codigo, aparelho: p.aparelho, ate: p.ate || 0, primeiro: p.primeiro || 0, pessoas: pessoasDe.get(p.aparelho) || new Set(), nomes: nomesDe.get(p.aparelho) || new Set() }));
  const cod = agrupar(cods), ap = new Map();
  for (const c of cods) ap.set(c.aparelho, cod.get(c.codigo));
  const conhecidos = cods.filter(c => c.pessoas.size).length;
  GRUPOS.dados = { cod, ap, nomes: nomesVer, conhecidos, total: cods.length };
  GRUPOS.t = Date.now();
  return GRUPOS.dados;
}
export const esquecerGrupos = () => { GRUPOS.t = 0; };
