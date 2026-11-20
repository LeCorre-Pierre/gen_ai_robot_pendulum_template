// Simule le DOM et la machine a etats de ecran-robot.html, puis deroule la navigation.
const fs = require("fs");
const html = fs.readFileSync("ecran-robot.html", "utf8");
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1];

let bad = [];

function makeCtx(label) {
  const store = {};
  const data = new Uint8ClampedArray(128 * 64 * 4);
  const noop = (name) => (...args) => {
    for (const a of args) {
      if (typeof a === "number" && !Number.isFinite(a)) bad.push(label + ":" + name + " NaN");
    }
    if (name === "getImageData") return { data };
    return undefined;
  };
  return new Proxy(store, {
    get(t, p) { if (p in t) return t[p]; if (typeof p !== "string") return undefined; return noop(p); },
    set(t, p, v) { t[p] = v; return true; }
  });
}

function makeEl(tag) {
  const e = {
    tagName: tag, style: {}, children: [], textContent: "", innerHTML: "", checked: false,
    _cls: new Set(), _h: {},
    classList: {
      add(c) { e._cls.add(c); },
      remove(c) { e._cls.delete(c); },
      toggle(c, f) {
        if (f === undefined) { e._cls.has(c) ? e._cls.delete(c) : e._cls.add(c); }
        else if (f) e._cls.add(c); else e._cls.delete(c);
      },
      contains(c) { return e._cls.has(c); }
    },
    addEventListener(t, fn) { e._h[t] = fn; },
    insertBefore(n) { e.children.unshift(n); },
    removeChild(n) { e.children = e.children.filter((x) => x !== n); },
    appendChild(n) { e.children.push(n); },
    get firstChild() { return e.children[0] || null; },
    get lastChild() { return e.children[e.children.length - 1] || null; },
    getContext() { return makeCtx("canvas"); }
  };
  return e;
}

const els = new Map();
const document = {
  getElementById(id) {
    if (!els.has(id)) els.set(id, makeEl("div"));
    return els.get(id);
  },
  createElement(tag) { return makeEl(tag); }
};

const timers = new Map();
let tid = 1;
const setTimeout_ = (fn) => { const id = tid++; timers.set(id, fn); return id; };
const clearTimeout_ = (id) => timers.delete(id);
function fireTimers() {
  const fns = [...timers.values()];
  timers.clear();
  fns.forEach((f) => f());
}

const state = () => document.getElementById("sname").textContent;
const click = (id) => { const h = document.getElementById(id)._h.click; if (!h) throw new Error("pas de handler sur " + id); h(); };

try {
  new Function("document", "performance", "requestAnimationFrame", "setTimeout", "clearTimeout", code)(
    document,
    { now: () => Date.now() },
    () => 1,
    setTimeout_,
    clearTimeout_
  );
} catch (e) {
  console.log("ECHEC AU CHARGEMENT :", e.message);
  process.exit(1);
}

const steps = [];
function expect(label, want) {
  const got = state();
  const ok = got === want;
  steps.push((ok ? "OK  " : "KO  ") + label + " → " + got + (ok ? "" : " (attendu " + want + ")"));
  if (!ok) bad.push(label);
}

expect("après mise sous tension", "BOOT");
fireTimers(); expect("fin de séquence", "CALIB");
fireTimers(); expect("fin de calibration", "IDLE");
click("b1"); expect("B1 en IDLE (armement)", "BALANCE");
click("b2"); expect("B2 en BALANCE (ignoré)", "BALANCE");
click("b1"); expect("B1 en BALANCE (arrêt)", "IDLE");
click("b2"); expect("B2 en IDLE (recalibration)", "CALIB");
fireTimers(); expect("fin de calibration", "IDLE");
click("fall"); expect("chute simulée", "FAULT");
click("b1"); expect("B1 en FAULT (ignoré)", "FAULT");
click("b2"); expect("B2 en FAULT (acquittement)", "IDLE");
click("selftest"); expect("autotest page 1", "TEST 1/6");
fireTimers(); click("b1"); expect("page 2 (IMU vu)", "TEST 2/6");
fireTimers(); click("b1"); expect("page 3 (encodeurs)", "TEST 3/6");
fireTimers(); click("b1"); expect("page 4 (moteurs)", "TEST 4/6");
fireTimers(); click("b1"); expect("page 5 (courant)", "TEST 5/6");
click("b1"); expect("page 6 (batterie)", "TEST 6/6");
fireTimers(); click("b1"); expect("bilan", "TEST BILAN");
click("b2"); expect("sortie du bilan, tout OK", "CALIB");
fireTimers(); expect("fin de calibration", "IDLE");
click("selftest"); expect("autotest page 1", "TEST 1/6");
click("b2"); expect("page 2 marquee KO", "TEST 2/6");
click("b2"); expect("page 3 marquee KO", "TEST 3/6");
click("b2"); expect("page 4 marquee KO", "TEST 4/6");
click("b2"); expect("page 5 marquee KO", "TEST 5/6");
click("b2"); expect("page 6 marquee KO", "TEST 6/6");
click("b2"); expect("bilan avec KO", "TEST BILAN");
click("b2"); expect("sortie du bilan en echec", "FAULT");
click("b2"); expect("acquittement", "IDLE");
click("reboot"); expect("redémarrage", "BOOT");

console.log("Scénario de navigation :");
steps.forEach((s) => console.log("  " + s));
const log = document.getElementById("log");
console.log("\nJournal : " + log.children.length + " entrées");
console.log("\nRESULTAT:", bad.length ? "ECHEC (" + bad.join(", ") + ")" : "navigation conforme");
process.exit(bad.length ? 1 : 0);
