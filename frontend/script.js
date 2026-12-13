// Se a página for aberta direto do disco (file://), aponta para a API local.
const API_URL = window.location.protocol === "file:" ? "http://localhost:5000" : "";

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

function mostrar(classe, html) {
  resultado.className = `resultado ${classe}`;
  resultado.innerHTML = html;
  resultado.hidden = false;
}

form.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  botao.disabled = true;
  try {
    const resposta = await fetch(`${API_URL}/api/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(lerFormulario()),
    });
    const corpo = await resposta.json();
    if (!resposta.ok) {
      mostrar("erro", `<strong>Erro:</strong> ${corpo.erro}`);
      return;
    }
    const prob = corpo.probabilidade_inadimplencia;
    const detalhe =
      prob === undefined ? "" : `<p>Probabilidade estimada: <strong>${(prob * 100).toFixed(1)}%</strong></p>`;
    mostrar(corpo.classe === 1 ? "alto" : "baixo", `<strong>${corpo.rotulo}</strong>${detalhe}`);
  } catch {
    mostrar("erro", "<strong>Erro:</strong> não foi possível falar com o servidor.");
  } finally {
    botao.disabled = false;
  }
});
