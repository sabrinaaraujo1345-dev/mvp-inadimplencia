// A página é servida pela API Flask (http://localhost:5000), então as chamadas usam a mesma origem.
const form = document.getElementById("form");
const botao = document.getElementById("botao");
const resultado = document.getElementById("resultado");

function lerFormulario() {
  const dados = {};
  new FormData(form).forEach((valor, campo) => {
    dados[campo] = Number(valor);
  });
  return dados;
}

// Monta o resultado com textContent para não interpretar HTML vindo da resposta.
function mostrar(classe, titulo, detalhe) {
  resultado.className = `resultado ${classe}`;
  resultado.replaceChildren();
  const forte = document.createElement("strong");
  forte.textContent = titulo;
  resultado.append(forte);
  if (detalhe) {
    const p = document.createElement("p");
    p.textContent = detalhe;
    resultado.append(p);
  }
  resultado.hidden = false;
}

form.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  botao.disabled = true;
  try {
    const resposta = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(lerFormulario()),
    });
    const corpo = await resposta.json();
    if (!resposta.ok) {
      mostrar("erro", "Erro", corpo.erro);
      return;
    }
    const prob = corpo.probabilidade_inadimplencia;
    const detalhe = prob === undefined ? "" : `Probabilidade estimada: ${(prob * 100).toFixed(1)}%`;
    mostrar(corpo.classe === 1 ? "alto" : "baixo", corpo.rotulo, detalhe);
  } catch {
    mostrar("erro", "Erro", "não foi possível falar com o servidor.");
  } finally {
    botao.disabled = false;
  }
});
