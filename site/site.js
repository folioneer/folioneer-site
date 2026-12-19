// The menu, the language list and, on the home page, the systems' tabs and the way from part to part.
// Every sentence is in the pages. Without this script, each link and each part stays there.
const root = document.documentElement;
const narrow = matchMedia("(max-width: 760px)");
const toggles = [...document.querySelectorAll(".toggle")];
const [railToggle, barToggle] = toggles;

function openMenu(open) {
  root.classList.toggle("open", open);
  for (const toggle of toggles) {
    toggle.setAttribute("aria-expanded", open);
    toggle.setAttribute("aria-label", open ? toggle.dataset.close : toggle.dataset.open);
  }
}
function closeMenu() {
  openMenu(false);
  if (narrow.matches) barToggle.focus();
}
root.classList.add("js");
openMenu(false);
railToggle.onclick = () => (root.classList.contains("open") ? closeMenu() : openMenu(true));
barToggle.onclick = () => {
  openMenu(true);
  railToggle.focus();
};
document.querySelector(".shade").onclick = closeMenu;
for (const item of document.querySelectorAll(".item")) item.addEventListener("click", () => narrow.matches && openMenu(false));

const languages = document.querySelector(".lang");
addEventListener("click", (event) => {
  if (!languages.contains(event.target)) languages.open = false;
});
addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  if (languages.open) {
    languages.open = false;
    languages.querySelector("summary").focus();
  } else if (root.classList.contains("open")) closeMenu();
});

const tabs = [...document.querySelectorAll("[role=tab]")];
function pick(tab) {
  for (const one of tabs) {
    one.setAttribute("aria-selected", one === tab);
    one.tabIndex = one === tab ? 0 : -1;
    document.getElementById(one.getAttribute("aria-controls")).hidden = one !== tab;
  }
}
/** Opens the tab an address names (`#linux`), which its panel alone cannot do while hidden. */
function follow() {
  const tab = tabs.find((one) => `#${one.getAttribute("aria-controls")}` === location.hash);
  if (!tab) return;
  pick(tab);
  tab.closest("section").scrollIntoView();
}
if (tabs.length > 0) {
  tabs[0].parentElement.hidden = false;
  const agent = navigator.userAgent;
  pick(tabs[/Linux/.test(agent) && !/Android/.test(agent) ? 1 : 0]);
  tabs.forEach((tab, i) => {
    tab.onclick = () => pick(tab);
    tab.onkeydown = (event) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
      if (!step) return;
      const next = tabs[(i + step + tabs.length) % tabs.length];
      pick(next);
      next.focus();
    };
  });
  addEventListener("hashchange", follow);
  follow();
}

const steps = document.querySelector(".parts");
if (steps) {
  const parts = [...document.querySelectorAll(".part")];
  const footer = document.querySelector("footer");
  const dots = steps.querySelector(".dots");
  const [up, down] = steps.querySelectorAll(":scope > button");
  const top = (i) => parts[i].getBoundingClientRect().top - 64;
  const go = (i) => scrollTo({ top: i === 0 ? 0 : top(i) + scrollY });
  let at = 0;
  parts.forEach((part, i) => {
    const dot = document.createElement("button");
    dot.title = part.dataset.name;
    dot.setAttribute("aria-label", part.dataset.name);
    dot.onclick = () => go(i);
    dots.append(dot);
  });
  const mark = () => {
    const end = innerHeight + scrollY >= root.scrollHeight - 2;
    at = 0;
    parts.forEach((_, i) => {
      if (end || top(i) <= innerHeight * 0.35) at = i;
    });
    [...dots.children].forEach((dot, i) => (i === at ? dot.setAttribute("aria-current", "true") : dot.removeAttribute("aria-current")));
    up.disabled = scrollY < 2;
    down.disabled = end;
  };
  up.onclick = () => go(top(at) < -24 ? at : Math.max(0, at - 1));
  down.onclick = () => go(Math.min(parts.length - 1, at + 1));
  addEventListener("scroll", mark, { passive: true });
  addEventListener("resize", mark);
  // The last part and the footer share a screen.
  new ResizeObserver(() => {
    root.style.setProperty("--foot", `${footer.offsetHeight}px`);
    mark();
  }).observe(footer);
  steps.hidden = false;
}
