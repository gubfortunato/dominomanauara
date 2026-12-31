// 31/12 (dono): a conta de teste dele, para experimentar as novidades. Aqui fica só o resumo do número do aparelho (o número é sorteado e não
// sai daqui para trás). Ela entra como aparelho do dono, com data longe, para ficar fora de todos os números do painel.
import { sha } from './planos.js';
const CONTAS = ['a8237de460706fb931293dfea8989238cb7b65dcc23c9091ac9e1d3395397f80'];
export const TESTE_EM = 4070908800000;
export async function contaTeste(env, aparelho) {
  if (!CONTAS.includes(await sha('dmz-ct|' + aparelho))) return false;
  try { await env.DB.prepare('INSERT INTO dono_aparelhos (aparelho, em) VALUES (?, ?) ON CONFLICT(aparelho) DO UPDATE SET em = excluded.em').bind(aparelho, TESTE_EM).run(); } catch (e) {}
  return true;
}
