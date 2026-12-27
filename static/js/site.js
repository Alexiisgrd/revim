// Everything here is optional: the pages work without it.
const $ = (s, e = document) => [...e.querySelectorAll(s)];

// Offer the command for the reader's system.
if (/win/i.test(navigator.userAgentData?.platform || navigator.platform || ""))
  $(".installer input[id$=-win]").forEach(i => { i.checked = true; });

for (const b of $(".copy")) {
  const label = b.textContent, code = b.previousElementSibling, command = code.textContent;
  b.hidden = false;
  b.setAttribute("aria-live", "polite");
  b.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(command);
    } catch {           // no clipboard: select the text instead
      getSelection().selectAllChildren(code);
      return;
    }
    b.textContent = b.dataset.done;
    document.dispatchEvent(new CustomEvent("copied", { detail: b }));
    setTimeout(() => { b.textContent = label; }, 1800);
  });
}

// The plugins: by family, or by a word. motion.js makes the cards travel.
const cards = $(".cards .card"), search = document.querySelector(".filter input");
if (search) {
  const chips = $(".chips button"), none = document.querySelector(".none");
  let family = "";
  const apply = () => {
    const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const all = !family && !words.length;
    let n = 0;
    for (const c of cards) {
      const text = (c.querySelector(".ct").textContent).toLowerCase();
      const ok = c.classList.contains("all") ? all : (!family || c.dataset.g === family) && words.every(w => text.includes(w));
      c.hidden = !ok;
      n += ok;
    }
    none.hidden = n > 0;
  };
  const update = () => window.revimLayout ? window.revimLayout(apply) : apply();
  for (const b of chips) b.addEventListener("click", () => {
    family = b.dataset.g;
    chips.forEach(c => c.setAttribute("aria-pressed", c === b));
    update();
  });
  search.addEventListener("input", update);
  // As in Vim, / goes to the search.
  addEventListener("keydown", e => {
    if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey || e.target.closest("input, textarea, [contenteditable]")) return;
    e.preventDefault();
    search.focus();
  });
}

// Motion, with anime.js: on unless the reader or the system says no.
const root = document.documentElement, me = document.querySelector("script[data-anime]").dataset;
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const button = document.querySelector(".mot");
if (!still) {
  button.hidden = false;
  button.setAttribute("aria-pressed", root.classList.contains("motion"));
  button.addEventListener("click", () => {
    try { localStorage.motion = root.classList.contains("motion") ? "off" : "on"; } catch { return; }
    location.reload();
  });
}
if (root.classList.contains("motion")) {
  Promise.all([import(new URL(me.motion, location.href)), import(new URL(me.anime, location.href))])
    .then(([m, anime]) => m.default(anime))
    .catch(e => { root.classList.remove("motion"); console.error(e); });
}
