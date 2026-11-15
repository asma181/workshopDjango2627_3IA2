// Champs mot de passe : bouton afficher / masquer
document.querySelectorAll(".input-wrap input[type=password]").forEach((input) => {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "pw-toggle";
  btn.setAttribute("aria-label", "Afficher le mot de passe");
  btn.innerHTML = '<svg class="ico"><use href="#i-eye"/></svg>';
  btn.addEventListener("click", () => {
    input.type = input.type === "password" ? "text" : "password";
    btn.style.opacity = input.type === "password" ? 1 : .6;
  });
  input.parentElement.appendChild(btn);
});

// Menu mobile
const toggle = document.querySelector(".nav-toggle");
const nav = document.querySelector(".main-nav");
if (toggle && nav) {
  toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    toggle.setAttribute("aria-expanded", open);
  });
}

// Messages flash : disparition automatique
document.querySelectorAll(".msg").forEach((el) => {
  setTimeout(() => {
    el.style.transition = "opacity .4s, transform .4s";
    el.style.opacity = 0;
    el.style.transform = "translateX(30px)";
    setTimeout(() => el.remove(), 450);
  }, 5000);
});

// Compteurs animés (accueil)
const counters = document.querySelectorAll("[data-count]");
if (counters.length && "IntersectionObserver" in window) {
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      const el = entry.target;
      const end = parseInt(el.dataset.count, 10) || 0;
      const t0 = performance.now();
      const tick = (t) => {
        const p = Math.min((t - t0) / 900, 1);
        el.textContent = Math.round(end * p);
        if (p < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
      io.unobserve(el);
    });
  });
  counters.forEach((c) => io.observe(c));
}
