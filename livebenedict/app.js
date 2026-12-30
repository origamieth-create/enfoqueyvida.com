const initialComments = [
  { user: "@brian_matthews47", text: "llegué temprano… veamos", color: "#5c6bc0" },
  { user: "@sophia_miller", text: "¿alguien más acaba de entrar?", color: "#ec407a" },
  { user: "@david.carter_", text: "siento algo muy poderoso sobre esto…", color: "#26a69a" },
  { user: "@charlie_sterling", text: "viendo desde el norte", color: "#8d6e63" },
  { user: "@ellie.morris_", text: "paz para todos aquí", color: "#7e57c2" },
  { user: "@kevin_ross", text: "aún no sé de qué trata, pero me quedo hasta el final", color: "#42a5f5" },
  { user: "@mary_louise62", text: "siguiendo desde Madrid, España padre", color: "#ff7043" },
  { user: "@oswald1955", text: "viendo desde Ciudad de México", color: "#66bb6a" },
  { user: "@julianne_boston", text: "soy madre, padre ore por mí, las deudas me ahogan", color: "#ef5350" },
  { user: "@benedict_oliver", text: "San Benito mi protector", color: "#29b6f6" }
];

const liveFeedPool = [
  { user: "@elena_ramos91", text: "Amén, Señor, confío en tu misericordia", color: "#5c6bc0" },
  { user: "@carlos_mendoza", text: "viendo desde Bogotá, Colombia", color: "#26a69a" },
  { user: "@lucia_fernandez", text: "por favor ore por la salud de mi madre", color: "#ec407a" },
  { user: "@diego_alvarado", text: "no se salgan de la transmisión", color: "#ffa726" },
  { user: "@valeria_cruz", text: "recibo esta bendición en el nombre de Jesús", color: "#7e57c2" }
];

// Atualiza automaticamente a data da live para o dia atual do visitante
(function updateLiveDate() {
  const el = document.getElementById("liveHeadline");
  if (!el) return;
  const now = new Date();
  const dd = String(now.getDate()).padStart(2, "0");
  const mm = String(now.getMonth() + 1).padStart(2, "0");
  const yyyy = now.getFullYear();
  el.textContent = `ESTA ORACIÓN ESTUVO OCULTA... PERO HOY SERÁ REVELADA | EN VIVO A LAS 7:43 PM, ${dd}/${mm}/${yyyy}`;
})();

const chatList = document.getElementById("chatList");
const viewerTop = document.getElementById("viewerTop");
const viewerChat = document.getElementById("viewerChat");
const rewatchBar = document.getElementById("rewatchBar");
const videoEl = document.getElementById("mainVideo");

let topCount = 22363;
let chatCount = 5531;

function renderComment(item) {
  const row = document.createElement("div");
  row.className = "chat-item";
  const initial = item.user.replace(/^@/, "").charAt(0).toUpperCase();
  row.innerHTML = `
    <div class="chat-avatar" style="background:${item.color};">${initial}</div>
    <div class="chat-body"><strong>${item.user}</strong>${escapeHtml(item.text)}</div>
  `;
  chatList.appendChild(row);
  chatList.scrollTop = chatList.scrollHeight;
}

function escapeHtml(str) {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function showToast(msg) {
  const toast = document.getElementById("toast");
  toast.textContent = msg;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 2400);
}

function toggleFollow(btn) {
  const isFollowing = btn.classList.toggle("following");
  btn.textContent = isFollowing ? "Siguiendo" : "Seguir";
  showToast(isFollowing ? "Ahora sigues al Padre Michael Carter" : "Dejaste de seguir");
}

function sharePage() {
  if (navigator.clipboard) {
    navigator.clipboard.writeText(window.location.href).catch(() => {});
  }
  showToast("¡Enlace copiado al portapapeles!");
}

function toggleAbout() {
  const extra = document.getElementById("aboutExtra");
  const btn = document.getElementById("readMoreBtn");
  const open = extra.classList.toggle("open");
  btn.textContent = open ? "Leer menos" : "Leer más";
}

function submitComment(e) {
  e.preventDefault();
  const input = document.getElementById("chatInput");
  const text = input.value.trim();
  if (!text) return;
  renderComment({ user: "@tú", text, color: "#b89748" });
  input.value = "";
}

function rewatchVideo() {
  localStorage.removeItem("watched_live_es");
  rewatchBar.classList.remove("visible");
  if (videoEl) {
    videoEl.currentTime = 0;
    videoEl.play().catch(() => {});
  }
  showToast("Reiniciando transmisión...");
}

initialComments.forEach(renderComment);

if (localStorage.getItem("watched_live_es") === "1") {
  rewatchBar.classList.add("visible");
}

if (videoEl) {
  videoEl.addEventListener("play", () => {
    localStorage.setItem("watched_live_es", "1");
  });
}

let poolIdx = 0;
setInterval(() => {
  const item = liveFeedPool[poolIdx % liveFeedPool.length];
  poolIdx += 1;
  renderComment(item);

  topCount += Math.floor(Math.random() * 11) - 3;
  chatCount += Math.floor(Math.random() * 5) - 1;
  if (viewerTop) viewerTop.textContent = topCount.toLocaleString("es-ES");
  viewerChat.textContent = chatCount.toLocaleString("es-ES");
}, 5500);


// Pitch Wall: exibe o botão de checkout somente aos 30:20 (1820s) do vídeo
(function setupPitchWall() {
  const PITCH_TIME = 1820;
  const CHECKOUT = "https://pay.hotmart.com/V108971680A?off=cneaubgl";
  const ctaWrap = document.getElementById("ctaWrap");
  const ctaLink = document.getElementById("ctaLink");
  const video = document.getElementById("mainVideo");

  function buildCheckoutUrl() {
    try {
      const u = new URL(CHECKOUT);
      const params = new URLSearchParams(window.location.search);
      params.forEach((val, key) => {
        if (val && !u.searchParams.has(key)) u.searchParams.set(key, val);
      });
      return u.toString();
    } catch (e) {
      return CHECKOUT;
    }
  }

  if (ctaLink) {
    ctaLink.href = buildCheckoutUrl();
    ctaLink.addEventListener("click", () => {
      ctaLink.href = buildCheckoutUrl();
      if (window.fbq) {
        try { fbq("track", "InitiateCheckout"); } catch (e) {}
      }
    });
  }

  function unlockCta() {
    if (!ctaWrap) return;
    ctaWrap.classList.remove("pitch-hidden");
    ctaWrap.classList.add("pitch-visible");
  }

  window.addEventListener("vsl:liberar", unlockCta);

  if (video) {
    video.addEventListener("timeupdate", () => {
      if (video.currentTime >= PITCH_TIME) {
        unlockCta();
      }
    });
  }
})();



// Autoplay mudo imediato + overlay chamativo para ativar o áudio (Mobile + Desktop)
(function setupAutoplayUnmute() {
  const video = document.getElementById("mainVideo");
  const overlay = document.getElementById("unmuteOverlay");
  if (!video || !overlay) return;

  function tryAutoplayMuted() {
    video.muted = true;
    video.playsInline = true;
    const p = video.play();
    if (p && typeof p.catch === "function") {
      p.catch(() => {});
    }
  }

  function enableSound(e) {
    if (e) {
      e.preventDefault();
      e.stopPropagation();
    }
    video.muted = false;
    video.volume = 1;
    video.controls = true;
    overlay.classList.add("hidden");
    const p = video.play();
    if (p && typeof p.catch === "function") {
      p.catch(() => {});
    }
  }

  tryAutoplayMuted();
  document.addEventListener("DOMContentLoaded", tryAutoplayMuted, { once: true });
  window.addEventListener("load", tryAutoplayMuted, { once: true });
  window.addEventListener("pageshow", tryAutoplayMuted);

  // Tenta destravar autoplay mudo no primeiro toque fora do overlay, sem esconder o overlay
  document.addEventListener("touchstart", function firstTouch() {
    if (video.paused) tryAutoplayMuted();
    document.removeEventListener("touchstart", firstTouch);
  }, { passive: true });

  overlay.addEventListener("click", enableSound);
  overlay.addEventListener("touchend", enableSound, { passive: false });
  overlay.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      enableSound(e);
    }
  });

  video.addEventListener("volumechange", () => {
    if (!video.muted && video.volume > 0) {
      overlay.classList.add("hidden");
    }
  });
})();
