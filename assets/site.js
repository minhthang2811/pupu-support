/* The little day on the home page: tick three things, Pupu goes exploring and
   a postcard comes back. Nothing is stored and nothing is sent anywhere. */
(() => {
  const $ = (id) => document.getElementById(id);
  const offer = $("offer");
  if (offer && navigator.languages?.some((l) => l.toLowerCase().startsWith("vi"))) offer.hidden = false;

  const data = JSON.parse($("cards").textContent);
  const today = $("today"), arrived = $("arrived"), says = $("says");
  const boxes = [...today.querySelectorAll("input")];
  const picture = today.querySelector("picture");
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const wait = (ms) => new Promise((done) => setTimeout(done, ms));
  const poses = ["wave", "clap", "cheer", "backpack"];
  let deck = [], card = null;

  const src = (pose, still) => `${data.img}pupu/${pose}${still ? "-still" : ""}.webp`;
  const load = (url) => { const i = new Image(); i.src = url; return i.decode().catch(() => {}); };

  function draw() {
    if (!deck.length) deck = data.cards.map((c) => [Math.random(), c]).sort((a, b) => a[0] - b[0]).map((p) => p[1]);
    return deck.pop();
  }

  function pose(n) {
    picture.querySelector("source").srcset = src(poses[n], true);
    picture.querySelector("img").src = src(poses[n], false);
    says.textContent = data.says[n];
  }

  function deliver() {
    $("photo").src = `${data.img}postcards/${card.id}.webp`;
    $("place").textContent = `${data.from} ${card.place}`;
    $("note").textContent = card.note;
    $("send").textContent = data.send;
    today.hidden = true;
    arrived.hidden = false;
    arrived.classList.add("landing");
    $("postcard").focus({ preventScroll: true });
    arrived.scrollIntoView({ block: "nearest", behavior: calm.matches ? "auto" : "smooth" });
  }

  async function explore() {
    boxes.forEach((b) => (b.disabled = true));
    const photo = load(`${data.img}postcards/${card.id}.webp`);
    await wait(1300);
    today.classList.add("off");
    says.textContent = data.away;
    await Promise.all([wait(calm.matches ? 300 : 950), Promise.race([photo, wait(4000)])]);
    deliver();
  }

  boxes.forEach((box) => box.addEventListener("change", () => {
    const done = boxes.filter((b) => b.checked).length;
    if (done && !card) { // the first tick: fetch what comes next
      card = draw();
      poses.slice(1).concat("postcard").forEach((p) => load(src(p, calm.matches)));
    }
    pose(done);
    if (done === boxes.length) explore();
  }));

  $("again").addEventListener("click", () => {
    boxes.forEach((b) => { b.checked = false; b.disabled = false; });
    card = null;
    arrived.hidden = true;
    today.classList.remove("off");
    today.hidden = false;
    pose(0);
    boxes[0].focus({ preventScroll: true });
  });

  $("send").addEventListener("click", async () => {
    const url = data.link + card.id;
    if (navigator.share) {
      try { await navigator.share({ title: `${data.from} ${card.place}`, text: `${data.shareText} ${card.place}`, url }); return; }
      catch (e) { if (e.name === "AbortError") return; }
    }
    try { await navigator.clipboard.writeText(url); $("send").textContent = data.copied; }
    catch { location.href = url; }
  });
})();
