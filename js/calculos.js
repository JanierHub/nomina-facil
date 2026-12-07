/*
 * Calculadoras individuales: prima, cesantías e intereses, vacaciones, horas extra y recargos.
 * Funciones puras (sin DOM). Usa dias360 y formatoCOP de liquidacion.js.
 */
(function (root) {
  var enNode = typeof module !== "undefined" && module.exports;
  var config = enNode ? require("./config.js") : root.NF_CONFIG;
  var liq = enNode ? require("./liquidacion.js") : root.NF_LIQ;
  var dias360 = liq.dias360;

  function maxF(a, b) { return a > b ? a : b; }
  function minF(a, b) { return a < b ? a : b; }
  function r(n) { return Math.round(n); }

  function baseConAuxilio(salario, variable, auxilio, anio) {
    var V = config.valoresPara(anio).v;
    var tiene = auxilio === "si" ? true : auxilio === "no" ? false : salario <= 2 * V.smmlv;
    return { base: salario + (variable || 0) + (tiene ? V.auxilioTransporte : 0), tieneAuxilio: tiene, V: V };
  }

  /* Prima de servicios de un semestre. semestre: "AAAA-1" o "AAAA-2". */
  function prima(d) {
    var p = String(d.semestre).split("-");
    var anio = Number(p[0]), sem = p[1];
    var ini = anio + (sem === "1" ? "-01-01" : "-07-01");
    var fin = anio + (sem === "1" ? "-06-30" : "-12-31");
    var desde = d.fechaIngreso ? maxF(ini, d.fechaIngreso) : ini;
    var hasta = d.fechaCorte ? minF(fin, d.fechaCorte) : fin;
    if (!(d.salario > 0)) return { ok: false, error: "Indica el salario mensual." };
    if (hasta < desde) return { ok: false, error: "La fecha de ingreso es posterior al semestre elegido." };
    var b = baseConAuxilio(d.salario, d.variable, d.auxilio, anio);
    var dias = dias360(desde, hasta);
    return {
      ok: true, dias: dias, desde: desde, hasta: hasta, base: b.base, tieneAuxilio: b.tieneAuxilio,
      valor: r(b.base * dias / 360),
      fechaPago: sem === "1" ? "30 de junio de " + anio : "20 de diciembre de " + anio
    };
  }

  /* Cesantías e intereses de un año (o fracción). */
  function cesantias(d) {
    var anio = Number(d.anio);
    var ini = anio + "-01-01", fin = anio + "-12-31";
    var desde = d.fechaIngreso ? maxF(ini, d.fechaIngreso) : ini;
    var hasta = d.fechaCorte ? minF(fin, d.fechaCorte) : fin;
    if (!(d.salario > 0)) return { ok: false, error: "Indica el salario mensual." };
    if (hasta < desde) return { ok: false, error: "La fecha de ingreso es posterior al año elegido." };
    var b = baseConAuxilio(d.salario, d.variable, d.auxilio, anio);
    var dias = dias360(desde, hasta);
    var ces = b.base * dias / 360;
    var int = ces * dias * 0.12 / 360;
    return {
      ok: true, dias: dias, desde: desde, hasta: hasta, base: b.base, tieneAuxilio: b.tieneAuxilio,
      cesantias: r(ces), intereses: r(int),
      consignacion: "14 de febrero de " + (anio + 1), pagoIntereses: "31 de enero de " + (anio + 1)
    };
  }

  /* Vacaciones: 15 días hábiles por año trabajado, proporcional. */
  function vacaciones(d) {
    if (!d.fechaIngreso || !d.fechaCorte) return { ok: false, error: "Indica la fecha de ingreso y la fecha de corte." };
    if (d.fechaCorte < d.fechaIngreso) return { ok: false, error: "La fecha de corte no puede ser anterior al ingreso." };
    if (!(d.salario > 0)) return { ok: false, error: "Indica el salario mensual." };
    var dias = dias360(d.fechaIngreso, d.fechaCorte);
    var causados = dias * 15 / 360;
    var pendientes = Math.max(0, causados - (Number(d.diasTomados) || 0));
    return {
      ok: true, diasTrabajados: dias,
      causados: Math.round(causados * 100) / 100,
      pendientes: Math.round(pendientes * 100) / 100,
      valorDia: r(d.salario / 30),
      valor: r(d.salario / 30 * pendientes),
      puedeAcumular: pendientes > 30
    };
  }

  /* Reglas de horas según la fecha del periodo trabajado. */
  function reglasHoras(fecha) {
    var divisor = fecha >= "2026-07-15" ? 210 : fecha >= "2025-07-15" ? 220 : 230;
    var jornada = fecha >= "2026-07-15" ? 42 : fecha >= "2025-07-15" ? 44 : 46;
    var dominical = fecha >= "2027-07-01" ? 1.0 : fecha >= "2026-07-01" ? 0.9 : fecha >= "2025-07-01" ? 0.8 : 0.75;
    return { divisor: divisor, jornada: jornada, dominical: dominical, nocturno: 0.35 };
  }

  var TIPOS_HORA = [
    { id: "extraDiurna", nombre: "Hora extra diurna", factor: function (R) { return 1.25; } },
    { id: "extraNocturna", nombre: "Hora extra nocturna", factor: function (R) { return 1.75; } },
    { id: "recargoNocturno", nombre: "Recargo nocturno (hora ordinaria de noche)", factor: function (R) { return R.nocturno; } },
    { id: "dominicalDiurna", nombre: "Recargo dominical o festivo diurno", factor: function (R) { return R.dominical; } },
    { id: "dominicalNocturna", nombre: "Recargo dominical o festivo nocturno", factor: function (R) { return R.dominical + R.nocturno; } },
    { id: "extraDominicalDiurna", nombre: "Hora extra dominical o festiva diurna", factor: function (R) { return 1 + 0.25 + R.dominical; } },
    { id: "extraDominicalNocturna", nombre: "Hora extra dominical o festiva nocturna", factor: function (R) { return 1 + 0.75 + R.dominical; } }
  ];

  function horas(d) {
    if (!(d.salario > 0)) return { ok: false, error: "Indica el salario mensual." };
    var R = reglasHoras(d.fecha || "2026-12-01");
    var valorHora = d.salario / R.divisor;
    var filas = TIPOS_HORA.map(function (t) {
      var cant = Number((d.horas || {})[t.id]) || 0;
      var f = t.factor(R);
      return { id: t.id, nombre: t.nombre, horas: cant, factor: Math.round(f * 100) / 100, valorUnitario: r(valorHora * f), valor: r(valorHora * f * cant) };
    });
    var totalExtras = filas.filter(function (f) { return /^extra/.test(f.id); }).reduce(function (s, f) { return s + f.horas; }, 0);
    var avisos = [];
    if (totalExtras > 12 * 4.5) avisos.push("La ley permite máximo 2 horas extra al día y 12 a la semana.");
    return {
      ok: true, reglas: R, valorHora: r(valorHora), filas: filas,
      total: filas.reduce(function (s, f) { return s + f.valor; }, 0), avisos: avisos
    };
  }

  var api = { prima: prima, cesantias: cesantias, vacaciones: vacaciones, horas: horas, reglasHoras: reglasHoras, TIPOS_HORA: TIPOS_HORA };
  if (enNode) module.exports = api; else root.NF_CALC = api;
})(this);
