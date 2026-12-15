// Aviso fixo no topo enquanto a interface roda no modo demonstração (CONFIG.MOCK).
// A altura da faixa vai para --faixa-demo, que o CSS desconta das telas de altura cheia.

import { h } from "./util.js";

export function mostrarFaixaDeDemonstracao() {
  const faixa = h("div", { class: "faixa-demo", role: "note" },
    h("span", {}, "Demonstração: dados fictícios e respostas simuladas, sem modelo de IA."),
    h("span", { class: "faixa-demo-detalhe" }, " O sistema completo roda com back-end e modelo próprios."),
  );
  document.body.prepend(faixa);

  const guardarAltura = () => document.documentElement.style.setProperty("--faixa-demo", `${faixa.offsetHeight}px`);
  new ResizeObserver(guardarAltura).observe(faixa);
  guardarAltura();
}
