// Points the buttons at the latest version's files, and lists the versions before it.
// Without it (no script, or GitHub out of reach) every link opens the page of the versions.
const RELEASES = "https://api.github.com/repos/folioneer/folioneer/releases?per_page=100";
const KINDS = { windows: /_x64-setup\.exe$/, appimage: /\.AppImage$/, deb: /_amd64\.deb$/, mcpb: /\.mcpb$/ };
const PREVIOUS_SHOWN = 5;

const language = document.documentElement.lang;
const fileOf = (release, kind) => release.assets.find((asset) => KINDS[kind].test(asset.name));
const megabytes = (bytes) =>
  new Intl.NumberFormat(language, { maximumFractionDigits: 0 }).format(bytes / 1e6) +
  (language === "fr" ? " Mo" : " MB");
const day = (iso) => new Intl.DateTimeFormat(language, { dateStyle: "long" }).format(new Date(iso));
const version = (release) => release.tag_name.replace(/^v/, "");

function link(asset, text) {
  const a = document.createElement("a");
  a.href = asset.browser_download_url;
  a.textContent = text;
  return a;
}

async function show() {
  const answer = await fetch(RELEASES);
  if (!answer.ok) return;
  const releases = (await answer.json()).filter(
    (release) => !release.draft && !release.prerelease && fileOf(release, "windows"),
  );
  if (releases.length === 0) return;
  const [latest, ...previous] = releases;

  for (const kind of Object.keys(KINDS)) {
    const file = fileOf(latest, kind);
    if (!file) continue;
    for (const button of document.querySelectorAll(`[data-download="${kind}"]`)) button.href = file.browser_download_url;
    for (const about of document.querySelectorAll(`[data-about="${kind}"]`)) {
      about.textContent = `Version ${version(latest)} · ${megabytes(file.size)}`;
    }
    // The exact name: `Folioneer_*` would take in every version kept in the folder.
    for (const name of document.querySelectorAll(`[data-file="${kind}"]`)) name.textContent = file.name;
  }

  const rows = document.getElementById("previous-rows");
  if (!rows) return;
  rows.replaceChildren(
    ...previous.slice(0, PREVIOUS_SHOWN).map((release) => {
      const row = document.createElement("tr");
      const name = document.createElement("th");
      name.scope = "row";
      name.textContent = version(release);
      const date = document.createElement("td");
      date.textContent = day(release.published_at);
      const files = document.createElement("td");
      for (const [kind, text] of [["windows", "Windows"], ["appimage", "AppImage"], ["deb", ".deb"]]) {
        const file = fileOf(release, kind);
        if (file) files.append(link(file, text), " ");
      }
      row.append(name, date, files);
      return row;
    }),
  );
  document.getElementById("previous-table").hidden = previous.length === 0;
}

// The first button names the visitor's system; it leads to the installation until the file is known.
const system = /Windows/.test(navigator.userAgent) ? "windows" : /Linux/.test(navigator.userAgent) && !/Android/.test(navigator.userAgent) ? "deb" : null;
const first = document.getElementById("get");
if (first && system) {
  first.dataset.download = system;
  first.querySelector("small").dataset.about = system;
  first.querySelector("b").textContent = first.dataset[system];
}
show().catch(() => {});
