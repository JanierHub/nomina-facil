// Ejecutar con: node tests/liquidacion.test.js
const assert = require("assert");
const { calcular, dias360 } = require("../js/liquidacion.js");

let pasaron = 0;
function prueba(nombre, fn) {
  try { fn(); pasaron++; console.log("✔ " + nombre); }
  catch (e) { console.error("✘ " + nombre + "\n  " + e.message); process.exitCode = 1; }
}
const valor = (r, id) => r.conceptos.find(c => c.id === id).valor;

prueba("días 360: año completo", () => assert.strictEqual(dias360("2026-01-01", "2026-12-31"), 360));
prueba("días 360: febrero completo cuenta 30", () => assert.strictEqual(dias360("2026-02-01", "2026-02-28"), 30));
prueba("días 360: mes de 31 días cuenta 30", () => assert.strictEqual(dias360("2026-01-01", "2026-01-31"), 30));
prueba("días 360: medio mes", () => assert.strictEqual(dias360("2026-01-16", "2026-01-30"), 15));
prueba("días 360: semestre", () => assert.strictEqual(dias360("2026-07-01", "2026-12-31"), 180));

prueba("año completo con salario mínimo 2026", () => {
  const r = calcular({
    fechaIngreso: "2026-01-01", fechaRetiro: "2026-12-31", salario: 1750905,
    auxilio: "auto", diasSalarioPendiente: 0, diasVacacionesTomadas: 0,
    tipoContrato: "indefinido", motivo: "renuncia"
  });
  assert.ok(r.tieneAuxilio);
  assert.strictEqual(valor(r, "cesantias"), 2000000);   // (1.750.905 + 249.095) × 360 / 360
  assert.strictEqual(valor(r, "intereses"), 240000);    // 12 %
  assert.strictEqual(valor(r, "prima"), 1000000);       // segundo semestre: 180 días
  assert.strictEqual(valor(r, "vacaciones"), 875453);   // 15 días sin auxilio
});

prueba("fórmulas con caso publicado (salario 2.400.000, 319 y 139 días)", () => {
  // Valores de ejemplo de gerencie.com: cesantías 2.126.667, intereses 226.136, prima 926.667
  const r = calcular({
    fechaIngreso: "2025-01-01", fechaRetiro: "2026-11-19", salario: 2400000, auxilio: "no",
    inicioCesantias: "2026-01-01", inicioPrima: "2026-07-01",
    diasSalarioPendiente: 0, diasVacacionesTomadas: 0, tipoContrato: "indefinido", motivo: "renuncia"
  });
  assert.strictEqual(r.periodoCesantias.dias, 319);
  assert.strictEqual(r.periodoPrima.dias, 139);
  assert.strictEqual(valor(r, "cesantias"), 2126667);
  assert.strictEqual(valor(r, "intereses"), 226136);
  assert.strictEqual(valor(r, "prima"), 926667);
});

prueba("auxilio automático: no aplica por encima de 2 SMMLV", () => {
  const r = calcular({ fechaIngreso: "2026-01-01", fechaRetiro: "2026-06-30", salario: 3600000, auxilio: "auto", tipoContrato: "indefinido", motivo: "renuncia" });
  assert.strictEqual(r.tieneAuxilio, false);
});

prueba("indemnización indefinido < 10 SMMLV, 3 años", () => {
  const r = calcular({ fechaIngreso: "2023-12-01", fechaRetiro: "2026-11-30", salario: 3000000, auxilio: "no", tipoContrato: "indefinido", motivo: "sin_justa_causa" });
  assert.strictEqual(r.diasTotales, 1080);
  assert.strictEqual(valor(r, "indemnizacion"), 7000000); // 30 + 20 + 20 = 70 días × 100.000
});

prueba("indemnización indefinido ≥ 10 SMMLV, 2 años", () => {
  const r = calcular({ fechaIngreso: "2024-12-01", fechaRetiro: "2026-11-30", salario: 18000000, auxilio: "no", tipoContrato: "indefinido", motivo: "sin_justa_causa" });
  assert.strictEqual(valor(r, "indemnizacion"), 21000000); // 20 + 15 = 35 días × 600.000
});

prueba("indemnización término fijo: días faltantes", () => {
  const r = calcular({ fechaIngreso: "2026-01-01", fechaRetiro: "2026-09-30", fechaFinPactada: "2026-12-31", salario: 3000000, auxilio: "no", tipoContrato: "fijo", motivo: "sin_justa_causa" });
  assert.strictEqual(valor(r, "indemnizacion"), 9000000); // 90 días
});

prueba("indemnización obra o labor: mínimo 15 días", () => {
  const r = calcular({ fechaIngreso: "2026-01-01", fechaRetiro: "2026-09-30", fechaFinPactada: "2026-10-05", salario: 3000000, auxilio: "no", tipoContrato: "obra", motivo: "sin_justa_causa" });
  assert.strictEqual(valor(r, "indemnizacion"), 1500000);
});

prueba("renuncia no genera indemnización", () => {
  const r = calcular({ fechaIngreso: "2020-01-01", fechaRetiro: "2026-06-30", salario: 3000000, tipoContrato: "indefinido", motivo: "renuncia" });
  assert.ok(!r.conceptos.some(c => c.id === "indemnizacion"));
});

prueba("salario integral sin prestaciones", () => {
  const r = calcular({ fechaIngreso: "2026-01-01", fechaRetiro: "2026-06-30", salario: 23000000, salarioIntegral: true, tipoContrato: "indefinido", motivo: "renuncia" });
  assert.strictEqual(valor(r, "cesantias"), 0);
  assert.strictEqual(valor(r, "prima"), 0);
  assert.ok(valor(r, "vacaciones") > 0);
});

prueba("valida fechas invertidas", () => {
  const r = calcular({ fechaIngreso: "2026-05-01", fechaRetiro: "2026-01-01", salario: 2000000 });
  assert.strictEqual(r.ok, false);
});

console.log(`\n${pasaron} pruebas pasaron`);
