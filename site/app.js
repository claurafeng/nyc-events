const $ = id => document.getElementById(id);
const TZ = "America/New_York";
const dayFmt = new Intl.DateTimeFormat("en-US", {weekday: "short", month: "short", day: "numeric", timeZone: TZ});
const timeFmt = new Intl.DateTimeFormat("en-US", {hour: "numeric", minute: "2-digit", timeZone: TZ});
let events = [];

function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text) n.textContent = text;
  return n;
}

function whenText(e) {
  const s = new Date(e.start), en = new Date(e.end);
  const sameDay = dayFmt.format(s) === dayFmt.format(en);
  const openEnded = e.end.includes("T23:59:59");   // no real end time known
  let t = `${dayFmt.format(s)} · ${timeFmt.format(s)}`;
  if (sameDay && !openEnded) t += ` – ${timeFmt.format(en)}`;
  else if (!sameDay) t += ` → ${dayFmt.format(en)}`;
  return t;
}

function inRange(e, when) {
  if (when === "all") return true;
  const start = new Date(e.start), end = new Date(e.end);
  const d0 = new Date(); d0.setHours(0, 0, 0, 0);
  let from = d0, to = new Date(d0); to.setDate(to.getDate() + 1);
  if (when === "weekend") {
    from = new Date(d0);
    from.setDate(from.getDate() + (d0.getDay() === 0 ? -1 : 6 - d0.getDay()));
    to = new Date(from); to.setDate(from.getDate() + 2);
  }
  return start < to && end >= from;
}

function fill(id, values) {
  [...new Set(values.filter(Boolean))].sort().forEach(v => {
    const o = document.createElement("option"); o.value = o.textContent = v;
    $(id).appendChild(o);
  });
}

function render() {
  const list = $("list"); list.replaceChildren();
  const shown = events.filter(e => inRange(e, $("when").value)
    && (!$("category").value || e.categories.includes($("category").value))
    && (!$("borough").value || e.borough === $("borough").value)
    && (!$("free").checked || e.is_free)
    && (!$("curated").checked || e.curated));
  $("count").textContent = shown.length === 1 ? "1 event" : `${shown.length} events`;
  if (!shown.length) list.appendChild(el("p", "meta", "No events match these filters."));
  shown.forEach(e => {
    const card = el("div", "card");
    card.appendChild(el("div", "when", whenText(e)));
    const a = el("a", "", e.title);
    a.href = /^https?:\/\//.test(e.url) ? e.url : "#";
    card.appendChild(a);
    card.appendChild(el("p", "meta", [e.venue, e.borough].filter(Boolean).join(" · ")));
    const tags = el("div", "tags");
    if (e.curated) tags.appendChild(el("span", "tag pick", "Editor's pick"));
    if (e.is_free) tags.appendChild(el("span", "tag free", "Free"));
    e.categories.slice(0, 3).forEach(c => tags.appendChild(el("span", "tag", c)));
    card.appendChild(tags);
    if (e.source_name) card.appendChild(el("p", "via", "via " + e.source_name));
    list.appendChild(card);
  });
}

fetch("data/events.json").then(r => r.json()).then(data => {
  events = data.filter(e => new Date(e.end) >= new Date());
  fill("category", events.flatMap(e => e.categories));
  fill("borough", events.map(e => e.borough));
  ["when", "category", "borough", "free", "curated"].forEach(id => $(id).addEventListener("input", render));
  render();
}).catch(() => { $("count").textContent = "Couldn't load events."; });