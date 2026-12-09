// URL du backend : injectée par config.js (généré à partir de la variable d'environnement API_URL du conteneur)
const API_URL = window.API_URL || "http://localhost:5000";

const valueEl = document.getElementById("value");
const statusEl = document.getElementById("status");

function setStatus(text, isError = false) {
  statusEl.textContent = text;
  statusEl.className = isError ? "error" : "";
}

async function call(path) {
  setStatus("Chargement…");
  try {
    const res = await fetch(`${API_URL}${path}`, { method: path === "/cpt" ? "GET" : "POST" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    valueEl.textContent = data.cpt;
    setStatus("OK");
  } catch (err) {
    setStatus(`Erreur : ${err.message}`, true);
  }
}

document.getElementById("incr").addEventListener("click", () => call("/incr"));
document.getElementById("decr").addEventListener("click", () => call("/decr"));
document.getElementById("refresh").addEventListener("click", () => call("/cpt"));

call("/cpt");