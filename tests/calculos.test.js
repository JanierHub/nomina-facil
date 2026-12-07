// Ejecutar con: node tests/calculos.test.js
const assert = require("assert");
const C = require("../js/calculos.js");

let pasaron = 0;
function prueba(nombre, fn) {
  try { fn(); pasaron++; console.log("✔ " + nombre); }
  catch (e) { console.error("✘ " + nombre + "\n  " + e.message); process.exitCode = 1; }
}

prueba("prima semestre completo con mínimo", () => {
  const r = C.prima({ salario: 1750905, auxilio: "auto", semestre: "2026-2" });
  assert.strictEqual(r.dias, 180);
  assert.strictEqual(r.valor, 1000000);
});
prueba("prima proporcional desde ingreso", () => {
  const r = C.prima({ salario: 1750905, auxilio: "auto", semestre: "2026-2", fechaIngreso: "2026-10-01" });
  assert.strictEqual(r.dias, 90);
  assert.strictEqual(r.valor, 500000);
});
prueba("cesantías e intereses año completo", () => {
  const r = C.cesantias({ salario: 1750905, auxilio: "auto", anio: 2026 });
  assert.strictEqual(r.cesantias, 2000000);
  assert.strictEqual(r.intereses, 240000);
});
prueba("cesantías sin auxilio por encima de 2 SMMLV", () => {
  const r = C.cesantias({ salario: 3600000, auxilio: "auto", anio: 2026 });
  assert.strictEqual(r.tieneAuxilio, false);
  assert.strictEqual(r.cesantias, 3600000);
});
prueba("vacaciones un año", () => {
  const r = C.vacaciones({ salario: 3000000, fechaIngreso: "2025-12-01", fechaCorte: "2026-11-30" });
  assert.strictEqual(r.causados, 15);
  assert.strictEqual(r.valor, 1500000);
});
prueba("hora ordinaria desde 15 jul 2026: divisor 210", () => {
  const r = C.horas({ salario: 1750905, fecha: "2026-12-01", horas: { extraDiurna: 1 } });
  assert.strictEqual(r.valorHora, 8338);
  assert.strictEqual(r.filas[0].valorUnitario, 10422);
});
prueba("hora ordinaria antes del 15 jul 2026: divisor 220", () => {
  const r = C.horas({ salario: 1750905, fecha: "2026-03-01", horas: {} });
  assert.strictEqual(r.valorHora, 7959);
  assert.strictEqual(r.reglas.dominical, 0.8);
});
prueba("extra dominical diurna con recargo 90 %", () => {
  const r = C.horas({ salario: 2100000, fecha: "2026-12-01", horas: { extraDominicalDiurna: 2 } });
  // hora = 10.000; factor 2,15 → 21.500 × 2
  assert.strictEqual(r.total, 43000);
});

console.log(`\n${pasaron} pruebas pasaron`);
