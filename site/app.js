const $ = id => document.getElementById(id);
let events = [];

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
  values.filter(Boolean).sort().forEach(v => {
    const o = document.createElement("option"); o.value = o.textContent = v;
    $(id).appendChild(o);
  });
}

function render() {
  const list = $("list"); list.replaceChildren();
  events.filter(e => inRange(e, $("when").value)
      && (!$("category").value || e.category === $("category").value)
      && (!$("borough").value || e.borough === $("borough").value)
      && (!$("free").checked || e.is_free))
    .forEach(e => {
      const card = document.createElement("div");
      const a = document.createElement("a");
      a.textContent = e.title;
      a.href = /^https?:\/\//.test(e.url) ? e.url : "#";
      const meta = document.createElement("p");
      meta.textContent = `${new Date(e.start).toLocaleString()} · ${e.venue}`;
      card.append(a, meta); list.appendChild(card);
    });
}

fetch("data/events.json").then(r => r.json()).then(data => {
  events = data.filter(e => new Date(e.end) >= new Date());
  fill("category", [...new Set(events.map(e => e.category))]);
  fill("borough", [...new Set(events.map(e => e.borough))]);
  ["when", "category", "borough", "free"].forEach(id => $(id).addEventListener("input", render));
  render();
});