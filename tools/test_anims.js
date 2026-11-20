// Teste les 20 fonctions d'animation hors navigateur : exceptions et coordonnees NaN.
const fs = require("fs");
const html = fs.readFileSync("ecran-robot.html", "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const code = script.slice(script.indexOf("var W = 128"), script.indexOf("var ANIMS"));

const bad = [];

function makeCtx(label) {
  const store = {};
  const data = new Uint8ClampedArray(128 * 64 * 4);
  const noop = (name) => (...args) => {
    for (const a of args) {
      if (typeof a === "number" && !Number.isFinite(a)) bad.push(label + " : " + name + " recoit " + a);
    }
    if (name === "getImageData") return { data: data, width: 128, height: 64 };
    return undefined;
  };
  return new Proxy(store, {
    get(t, p) {
      if (p in t) return t[p];
      if (p === "canvas") return { width: 128, height: 64 };
      if (typeof p !== "string") return undefined;
      return noop(p);
    },
    set(t, p, v) { t[p] = v; return true; }
  });
}

const sandboxDoc = {
  createElement: () => ({ width: 0, height: 0, getContext: () => makeCtx("mask") })
};

const fn = new Function("document", "Math", code + "\nreturn {ANIMS_TEST:null};");
try {
  fn(sandboxDoc, Math);
} catch (e) {
  console.log("ECHEC DU CHARGEMENT :", e.message);
  process.exit(1);
}

// réévalue pour récupérer les fonctions déclarées dans la portée
const probe = new Function("document", "Math", code + `
  return {
    f: [aPendule,aCRT,aMatrix,aLoader,aRadar,aEgaliseur,aCountdown,aImpact,aBricks,aECG,
        aSweet,aElan,aWave,aSpace,aTime,aChip,aSpread,aGundam,aHappy,aTransition]
  };`);
const { f } = probe(sandboxDoc, Math);

const names = ["pendule","crt","matrix","loader","radar","egaliseur","countdown","impact","bricks","ecg",
               "sweet","elan","wave","space","time","chip","spread","gundam","happy","transition"];

let frames = 0;
for (let i = 0; i < f.length; i++) {
  const ctx = makeCtx(names[i]);
  for (let k = 0; k <= 20; k++) {
    const t = k / 20;
    try { f[i](ctx, t); frames++; }
    catch (e) { bad.push(names[i] + " t=" + t + " EXCEPTION " + e.message); }
  }
}

console.log("animations testees :", f.length);
console.log("images simulees   :", frames);
if (bad.length) {
  console.log("PROBLEMES :");
  [...new Set(bad)].slice(0, 20).forEach((b) => console.log("  -", b));
  process.exit(1);
}
console.log("RESULTAT: aucune exception, aucune coordonnee NaN sur les 20 animations.");
