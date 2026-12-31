// 02/12 (dono, seguindo a ordem da análise: "1º, descobrir onde os novos param antes da primeira mão"): o caminho de entrada,
// contado sem saber quem. Cada aparelho novo manda cada passo uma vez só (abriu, tocou em Começar, fez o perfil, escolheu nas
// boas-vindas, começou a lição ou a partida treino, a primeira mão de verdade, a primeira mão inteira e a primeira partida
// inteira) e se o jogo estava no navegador, no app instalado ou dentro de outro app (Instagram, WhatsApp...). Fica só a conta
// por dia, passo e jeito de abrir: sem código do aparelho, sem apelido. 120 dias.
import { diaBR } from './planos.js';
export const PASSOS_FUNIL = ['entrada', 'comecar', 'perfil', 'bv-aprender', 'bv-ja', 'bv-pulou', 'licao', 'treino', 'mao', 'mao-fim', 'partida-fim',
  // 24/12 (dono): quantos aparelhos veem e tocam na janela "Continue no navegador", na pergunta do Instagram e no convite do Natal
  'dentro-ver', 'dentro-ir', 'dentro-nao', 'dentro-levou', 'insta-ver', 'insta-ir', 'insta-ja', 'natal-ver', 'natal-convidar', 'natal-copiar',
  'natal-aviso-ver', 'natal-aviso-ligou', 'natal-aviso-inst', 'natal-aviso-nao', 'natal-acaba-ver', 'natal-acaba-planos', 'natal-fim-ver', 'natal-fim-planos', 'natal-ultimo-ver', 'natal-ultimo-ir',
  'amigo-ver', 'amigo-mandar', 'amigo-copiar', 'amigo-chegou',
  'mesmo-ver', 'mesmo-eu', 'mesmo-suporte', 'mesmo-nao'];   // 31/12: Traga um amigo
const MODOS = ['navegador', 'app', 'dentro'];
// POST /funil {passo, modo} (o app manda pelo sendBeacon, como texto)
export async function anotarFunil(req, env, origin, h) {
  let b; try { b = JSON.parse(await req.text()); } catch (e) { return h.json({ erro: 'formato' }, 400, origin); }
  if (!b || !PASSOS_FUNIL.includes(b.passo) || !MODOS.includes(b.modo)) return h.json({ erro: 'passo' }, 400, origin);
  const agora = Date.now();
  try {
    await env.DB.prepare('INSERT INTO funil_uso (dia, passo, modo, n) VALUES (?, ?, ?, 1) ON CONFLICT (dia, passo, modo) DO UPDATE SET n = n + 1')
      .bind(diaBR(agora), b.passo, b.modo).run();
    if (Math.random() < .01) await env.DB.prepare('DELETE FROM funil_uso WHERE dia < ?').bind(diaBR(agora - 120 * 86400000)).run();
  } catch (e) {}
  return h.json({ ok: true }, 200, origin);
}
