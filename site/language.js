// The pages at the root are in English. A visitor whose browser prefers another language of the site
// goes to the same page in it, unless they come from a page of the site: there, they chose.
// The languages are the page's own `hreflang` links, which stand before this script.
(() => {
  if (document.referrer.startsWith(`${location.origin}/`)) return;
  const pages = new Map([...document.querySelectorAll("link[hreflang]")].map((link) => [link.hreflang, new URL(link.href).pathname]));
  const wanted = navigator.languages.map((language) => language.toLowerCase().split("-")[0]).find((language) => pages.has(language));
  if (wanted && wanted !== document.documentElement.lang) location.replace(pages.get(wanted) + location.search + location.hash);
})();
