// 08/12 (dono: "uma única definição de sócio pagante ativo, e todos os painéis lendo da mesma fonte"). Sócio pagante
// ativo = a pessoa (o código de sócio, que vale para todos os aparelhos dela) com plano valendo agora, sem cortesia, sem
// presente do administrador que ela não pagou, sem os aparelhos de teste e os do administrador. Pagamentos, Acompanhamento,
// Relatório do dia, Crescimento e a lista "Sócios da Calçada" leem daqui.
// 21/12: e sem o tempo do presente de fim de ano (quem já foi sócio e ganhou o presente não volta a contar como pagante)
import { PRESENTE_SQL } from './natal.js';
import { grupos } from './pessoas.js';   // 22/12: a mesma pessoa com mais de um código conta uma vez
export const socioSQL = agora => `FROM planos p WHERE p.ate > ? AND p.aparelho NOT LIKE 'teste-%'
  AND p.aparelho NOT IN (SELECT aparelho FROM cortesias) AND p.aparelho NOT IN (SELECT aparelho FROM dono_aparelhos)
  AND NOT EXISTS (SELECT 1 FROM presentes_dono g WHERE g.aparelho = p.aparelho AND g.ate = p.ate AND g.tirado IS NULL
    AND NOT EXISTS (SELECT 1 FROM pedidos d WHERE d.aparelho = g.aparelho AND d.status = 'pago'))
  AND NOT ${PRESENTE_SQL('p', agora)}`;
// 22/12 (conferência do dono): "pessoas" agora são os grupos de códigos da mesma pessoa (pessoas.js); "codigos" é a conta de antes
export async function contarSocios(env, agora) {
  agora = agora || Date.now();
  try {
    const { results } = await env.DB.prepare(`SELECT p.codigo, p.aparelho ${socioSQL(agora)}`).bind(agora).all();
    const l = results || [];
    let g = null; try { g = await grupos(env); } catch (e) {}
    const pessoas = new Set(l.map(r => (g && g.cod.get(r.codigo)) || r.codigo)).size;
    return { pessoas, codigos: new Set(l.map(r => r.codigo)).size, aparelhos: l.length };
  } catch (e) { return { pessoas: 0, codigos: 0, aparelhos: 0, falhou: true }; }
}
// quantos já pagaram alguma vez (sem teste e sem os do administrador). 22/12: por pessoa (os códigos da mesma pessoa contam uma vez)
export async function jaPagaram(env) {
  try {
    const { results } = await env.DB.prepare(`SELECT DISTINCT aparelho FROM pedidos WHERE status = 'pago' AND aparelho IS NOT NULL AND aparelho <> ''
      AND aparelho NOT LIKE 'teste-%' AND aparelho NOT IN (SELECT aparelho FROM dono_aparelhos) AND aparelho NOT IN (SELECT aparelho FROM cortesias)`).all();
    let g = null; try { g = await grupos(env); } catch (e) {}
    return new Set((results || []).map(r => (g && g.ap.get(r.aparelho)) || r.aparelho)).size;
  } catch (e) { return 0; }
}
