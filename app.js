const state = {
  items: [],
  tab: "all",
  search: "",
  platform: "ALL",
  store: "ALL",
  sort: "discount"
};

const gridEl = document.getElementById("gamesGrid");
const toastEl = document.getElementById("toast");
const refreshBtn = document.getElementById("refreshBtn");
const lastUpdatedText = document.getElementById("lastUpdatedText");

function createFallbackCover(game) {
  const [c1, c2, c3] = game.palette || ["#00439c", "#00e5ff", "#070b14"];
  const safeTitle = game.title.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const words = safeTitle.split(" ");
  const lines = [];
  let current = "";
  words.forEach((w) => {
    if ((current + " " + w).trim().length > 15) {
      lines.push(current.trim());
      current = w;
    } else {
      current = (current + " " + w).trim();
    }
  });
  if (current) lines.push(current);

  const tspans = lines
    .slice(0, 4)
    .map((line, i) => `<tspan x="24" dy="${i === 0 ? 0 : 28}">${line}</tspan>`)
    .join("");

  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="360" height="480" viewBox="0 0 360 480">
      <defs>
        <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="${c1}"/>
          <stop offset="55%" stop-color="${c3}"/>
          <stop offset="100%" stop-color="${c2}"/>
        </linearGradient>
      </defs>
      <rect width="360" height="480" fill="url(#g)"/>
      <circle cx="290" cy="110" r="110" fill="${c2}" fill-opacity="0.22"/>
      <circle cx="70" cy="390" r="130" fill="${c1}" fill-opacity="0.32"/>
      <rect x="24" y="42" width="150" height="24" rx="6" fill="rgba(255,255,255,0.16)"/>
      <text x="34" y="58" fill="#ffffff" font-family="Arial, sans-serif" font-size="11" font-weight="bold">${game.genre.toUpperCase().slice(0, 20)}</text>
      <text x="24" y="210" fill="#ffffff" font-family="Arial, sans-serif" font-size="26" font-weight="900">${tspans}</text>
      <text x="24" y="385" fill="rgba(255,255,255,0.85)" font-family="Arial, sans-serif" font-size="14" font-weight="bold">${game.store.toUpperCase()}</text>
    </svg>
  `.trim();

  return "data:image/svg+xml;charset=UTF-8," + encodeURIComponent(svg);
}

function getDiscountPercent(item) {
  if (!item.regularPrice || item.regularPrice <= 0) return 0;
  if (item.price === 0) return 100;
  return Math.round(((item.regularPrice - item.price) / item.regularPrice) * 100);
}

function getStorePillClass(store) {
  const s = store.toLowerCase();
  if (s.includes("amazon")) return "amazon";
  if (s.includes("mediamarkt")) return "mediamarkt";
  if (s.includes("carrefour")) return "carrefour";
  if (s.includes("corte")) return "eci";
  if (s.includes("pccomponentes")) return "pccomp";
  if (s.includes("alcampo")) return "alcampo";
  if (s.includes("chollometro")) return "chollometro";
  return "plus";
}

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.add("show");
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => toastEl.classList.remove("show"), 4200);
}

function updateStats(items) {
  const deals = items.filter((i) => i.category === "deals");
  const plus = items.filter((i) => i.category !== "deals");
  const avg = deals.length
    ? Math.round(deals.reduce((acc, i) => acc + getDiscountPercent(i), 0) / deals.length)
    : 0;

  document.getElementById("statDealsCount").textContent = deals.length;
  document.getElementById("statAvgDiscount").textContent = `-${avg}%`;
  document.getElementById("statPlusCount").textContent = plus.length;
}

function render() {
  let list = [...state.items];

  if (state.tab !== "all") {
    list = list.filter((i) => i.category === state.tab);
  }
  if (state.platform !== "ALL") {
    list = list.filter((i) => i.platform.includes(state.platform));
  }
  if (state.store !== "ALL") {
    list = list.filter((i) => i.store === state.store);
  }
  if (state.search.trim()) {
    const q = state.search.toLowerCase();
    list = list.filter(
      (i) =>
        i.title.toLowerCase().includes(q) ||
        i.store.toLowerCase().includes(q) ||
        i.genre.toLowerCase().includes(q)
    );
  }

  if (state.sort === "discount") {
    list.sort((a, b) => getDiscountPercent(b) - getDiscountPercent(a));
  } else if (state.sort === "price-asc") {
    list.sort((a, b) => a.price - b.price);
  } else if (state.sort === "plus-first") {
    list.sort((a, b) => (a.price === 0 ? -1 : 1));
  }

  gridEl.innerHTML = list
    .map((item) => {
      const discount = getDiscountPercent(item);
      const isPlus = item.price === 0;
      const stripClass =
        item.platform === "PS5" ? "ps5" : item.platform === "PS4" ? "ps4" : "cross";
      const fallbackUrl = createFallbackCover(item);
      const coverUrl = item.cover || fallbackUrl;
      const pillClass = getStorePillClass(item.store);

      return `
        <article class="game-card">
          <div class="cover-wrap">
            <div class="ps-header-strip ${stripClass}">
              <span>${item.platform}</span>
              <span>${isPlus ? "PS PLUS" : "OFERTA ES"}</span>
            </div>
            <img src="${coverUrl}" referrerpolicy="no-referrer" data-fallback="${fallbackUrl}" onerror="this.onerror=null;this.src=this.dataset.fallback;" alt="Carátula de ${item.title}" loading="lazy" />
            <span class="badge-store">${item.store}</span>
            ${
              isPlus
                ? `<span class="badge-plus">INCLUIDO</span>`
                : `<span class="badge-discount">-${discount}%</span>`
            }
          </div>
          <div class="card-body">
            <div class="card-meta">
              <span class="store-pill ${pillClass}">${item.store}</span>
              <span class="genre-tag">${item.genre}</span>
            </div>
            <h2 class="card-title">${item.title}</h2>
            <p class="card-note">${item.note}</p>
            <div class="price-row">
              <div>
                ${
                  isPlus
                    ? `<span class="price-current free">Incluido en Plus</span>`
                    : `<span class="price-current">${item.price.toFixed(2).replace(".", ",")} €</span>`
                }
                <span class="price-old">${item.regularPrice.toFixed(2).replace(".", ",")} €</span>
              </div>
              <a class="btn-store" href="${item.url}" target="_blank" rel="noopener noreferrer">Ver en ${item.store}</a>
            </div>
          </div>
        </article>
      `;
    })
    .join("");
}

async function loadDeals(forceRefresh = false) {
  refreshBtn.classList.add("loading");
  try {
    const cacheBuster = forceRefresh ? `?t=${Date.now()}` : "";
    const res = await fetch(`data/deals.json${cacheBuster}`, { cache: "no-store" });
    const data = await res.json();
    state.items = data.items || [];
    const dt = new Date(data.lastUpdated || Date.now());
    lastUpdatedText.textContent = `Actualizado: ${dt.toLocaleString("es-ES", {
      day: "2-digit",
      month: "short",
      hour: "2-digit",
      minute: "2-digit"
    })}`;
    updateStats(state.items);
    render();
    if (forceRefresh) {
      showToast("Búsqueda actualizada con las últimas ofertas en tiendas de España y PS Plus.");
    }
  } catch (err) {
    showToast("Error cargando data/deals.json. Abre la web desde GitHub Pages.");
  } finally {
    setTimeout(() => refreshBtn.classList.remove("loading"), 450);
  }
}

document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    state.tab = btn.dataset.tab;
    render();
  });
});

document.getElementById("searchInput").addEventListener("input", (e) => {
  state.search = e.target.value;
  render();
});
document.getElementById("platformFilter").addEventListener("change", (e) => {
  state.platform = e.target.value;
  render();
});
document.getElementById("storeFilter").addEventListener("change", (e) => {
  state.store = e.target.value;
  render();
});
document.getElementById("sortFilter").addEventListener("change", (e) => {
  state.sort = e.target.value;
  render();
});
refreshBtn.addEventListener("click", () => loadDeals(true));

loadDeals(false);
