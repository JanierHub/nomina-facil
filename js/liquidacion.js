/*
 * Motor de cálculo de la liquidación de un contrato de trabajo en Colombia.
 * Funciones puras (sin DOM) para poder probarlas con Node: `node tests/liquidacion.test.js`.
 *
 * Convenciones legales usadas:
 *  - Año comercial de 360 días y meses de 30 días.
 *  - Cesantías:            base × días / 360                (art. 249 CST)
 *  - Intereses cesantías:  cesantías × días × 12 % / 360    (Ley 52 de 1975)
 *  - Prima de servicios:   base × días del semestre / 360   (art. 306 CST)
 *  - Vacaciones:           salario básico / 30 × días pendientes; se causan 15 días hábiles por año (art. 186 CST)
 *  - El auxilio de transporte entra en la base de cesantías, intereses y prima, no en vacaciones ni indemnización.
 *  - Indemnización por despido sin justa causa: art. 64 CST (modificado por la Ley 789 de 2002).
 *  - Salario integral (art. 132 CST): no genera prima, cesantías ni intereses.
 */
(function (root) {
  var config = (typeof module !== "undefined" && module.exports)
    ? require("./config.js")
    : root.NF_CONFIG;

  function parseFecha(s) {
    var p = String(s).split("-").map(Number);
    return { y: p[0], m: p[1], d: p[2] };
  }

  function esUltimoDiaFebrero(f) {
    if (f.m !== 2) return false;
    var bisiesto = (f.y % 4 === 0 && f.y % 100 !== 0) || f.y % 400 === 0;
    return f.d === (bisiesto ? 29 : 28);
  }

  /* Días entre dos fechas (ambas incluidas) con meses de 30 días. */
  function dias360(desde, hasta) {
    var a = typeof desde === "string" ? parseFecha(desde) : desde;
    var b = typeof hasta === "string" ? parseFecha(hasta) : hasta;
    var d1 = Math.min(a.d, 30);
    var d2 = (b.d === 31 || esUltimoDiaFebrero(b)) ? 30 : b.d;
    var n = (b.y - a.y) * 360 + (b.m - a.m) * 30 + (d2 - d1) + 1;
    return Math.max(0, n);
  }

  function maxFecha(a, b) { return a > b ? a : b; }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function siguienteDia(s) {
    var f = parseFecha(s);
    var dt = new Date(Date.UTC(f.y, f.m - 1, f.d + 1));
    return dt.getUTCFullYear() + "-" + pad(dt.getUTCMonth() + 1) + "-" + pad(dt.getUTCDate());
  }
  function redondear(n) { return Math.round(n); }

  /*
   * datos = {
   *   fechaIngreso: "AAAA-MM-DD", fechaRetiro: "AAAA-MM-DD",
   *   salario: number,                 // salario básico mensual
   *   variable: number,                // promedio mensual de horas extra, recargos y comisiones (opcional)
   *   salarioIntegral: boolean,
   *   auxilio: "auto" | "si" | "no",
   *   diasSalarioPendiente: number,    // días del último periodo sin pagar
   *   diasVacacionesTomadas: number,   // días de vacaciones ya disfrutados o pagados en todo el contrato
   *   inicioCesantias: "AAAA-MM-DD" | null,  // por defecto: 1 de enero del año de retiro (o ingreso)
   *   inicioPrima: "AAAA-MM-DD" | null,      // por defecto: inicio del semestre (o ingreso)
   *   tipoContrato: "indefinido" | "fijo" | "obra",
   *   motivo: "renuncia" | "justa_causa" | "sin_justa_causa" | "vencimiento",
   *   fechaFinPactada: "AAAA-MM-DD" | null   // contrato fijo u obra/labor
   * }
   */
  function calcular(datos) {
    var errores = [];
    if (!datos.fechaIngreso || !datos.fechaRetiro) errores.push("Indica la fecha de ingreso y la de retiro.");
    if (!(datos.salario > 0)) errores.push("Indica un salario mensual mayor que cero.");
    if (datos.fechaIngreso && datos.fechaRetiro && datos.fechaRetiro < datos.fechaIngreso)
      errores.push("La fecha de retiro no puede ser anterior a la de ingreso.");
    if (errores.length) return { ok: false, errores: errores };

    var retiro = parseFecha(datos.fechaRetiro);
    var cfg = config.valoresPara(retiro.y);
    var V = cfg.v;
    var avisos = [];
    if (cfg.provisional) avisos.push("Aún no hay valores legales cargados para " + retiro.y + "; se usaron los de " + cfg.anio + ".");

    var salario = Number(datos.salario) || 0;
    var variable = Number(datos.variable) || 0;
    var integral = !!datos.salarioIntegral;

    if (integral && salario < 13 * V.smmlv)
      avisos.push("El salario integral no puede ser inferior a 13 salarios mínimos (" + formatoCOP(13 * V.smmlv) + ").");
    if (!integral && salario < V.smmlv)
      avisos.push("El salario indicado es menor que el mínimo legal (" + formatoCOP(V.smmlv) + ") para jornada completa.");

    var tieneAuxilio;
    if (integral) tieneAuxilio = false;
    else if (datos.auxilio === "si") tieneAuxilio = true;
    else if (datos.auxilio === "no") tieneAuxilio = false;
    else tieneAuxilio = salario <= 2 * V.smmlv;
    var auxilio = tieneAuxilio ? V.auxilioTransporte : 0;

    var salarioOrdinario = salario + variable;          // base de indemnización y aportes
    var basePrestaciones = salarioOrdinario + auxilio;  // base de cesantías, intereses y prima

    var diasTotales = dias360(datos.fechaIngreso, datos.fechaRetiro);

    // Periodo de cesantías (por defecto desde el 1 de enero del año de retiro)
    var inicioAnio = retiro.y + "-01-01";
    var inicioCes = datos.inicioCesantias || maxFecha(datos.fechaIngreso, inicioAnio);
    inicioCes = maxFecha(inicioCes, datos.fechaIngreso);
    var diasCesantias = dias360(inicioCes, datos.fechaRetiro);

    // Periodo de prima (por defecto desde el inicio del semestre)
    var inicioSemestre = retiro.y + (retiro.m <= 6 ? "-01-01" : "-07-01");
    var inicioPri = datos.inicioPrima || maxFecha(datos.fechaIngreso, inicioSemestre);
    inicioPri = maxFecha(inicioPri, datos.fechaIngreso);
    var diasPrima = dias360(inicioPri, datos.fechaRetiro);

    var cesantias = 0, intereses = 0, prima = 0;
    if (!integral) {
      cesantias = basePrestaciones * diasCesantias / 360;
      intereses = cesantias * diasCesantias * 0.12 / 360;
      prima = basePrestaciones * diasPrima / 360;
    }

    // Vacaciones: 15 días por cada 360 trabajados, menos los ya tomados
    var diasVacCausados = diasTotales * 15 / 360;
    var diasVacPendientes = Math.max(0, diasVacCausados - (Number(datos.diasVacacionesTomadas) || 0));
    var vacaciones = salario / 30 * diasVacPendientes;

    // Salario y auxilio pendientes
    var diasPend = Math.max(0, Math.min(30, Number(datos.diasSalarioPendiente) || 0));
    var salarioPendiente = salarioOrdinario / 30 * diasPend;
    var auxilioPendiente = auxilio / 30 * diasPend;

    // Indemnización (art. 64 CST)
    var indemnizacion = 0, diasIndem = 0, notaIndem = "";
    if (datos.motivo === "sin_justa_causa") {
      var diario = salarioOrdinario / 30;
      if (datos.tipoContrato === "indefinido") {
        var menosDe10 = salarioOrdinario < 10 * V.smmlv;
        var primerAnio = menosDe10 ? 30 : 20;
        var adicional = menosDe10 ? 20 : 15;
        diasIndem = diasTotales <= 360 ? primerAnio : primerAnio + adicional * (diasTotales - 360) / 360;
        notaIndem = menosDe10
          ? "Contrato indefinido con salario inferior a 10 SMMLV: 30 días por el primer año y 20 por cada año adicional (proporcional)."
          : "Contrato indefinido con salario de 10 SMMLV o más: 20 días por el primer año y 15 por cada año adicional (proporcional).";
      } else if (datos.tipoContrato === "fijo" || datos.tipoContrato === "obra") {
        if (datos.fechaFinPactada && datos.fechaFinPactada > datos.fechaRetiro) {
          diasIndem = dias360(siguienteDia(datos.fechaRetiro), datos.fechaFinPactada);
        } else {
          diasIndem = 0;
          if (datos.tipoContrato === "fijo") avisos.push("Para calcular la indemnización de un contrato a término fijo indica la fecha de terminación pactada.");
        }
        if (datos.tipoContrato === "obra" && diasIndem < 15) diasIndem = 15;
        notaIndem = datos.tipoContrato === "fijo"
          ? "Contrato a término fijo: salarios del tiempo que faltaba para cumplir el plazo pactado."
          : "Contrato por obra o labor: salarios del tiempo que faltaba para terminar la obra, mínimo 15 días.";
      }
      indemnizacion = diario * diasIndem;
    }

    // Descuentos de ley sobre el salario pendiente (salud 4 % + pensión 4 %)
    var baseAportes = integral ? salarioPendiente * 0.7 : salarioPendiente;
    var descSalud = baseAportes * 0.04;
    var descPension = baseAportes * 0.04;
    if (salarioOrdinario >= 4 * V.smmlv)
      avisos.push("Con salario de 4 SMMLV o más también se descuenta el aporte al Fondo de Solidaridad Pensional, que esta versión no incluye.");

    var conceptos = [
      { id: "salario", nombre: "Salario pendiente", dias: diasPend, valor: redondear(salarioPendiente) },
      { id: "auxilio", nombre: "Auxilio de transporte pendiente", dias: diasPend, valor: redondear(auxilioPendiente) },
      { id: "cesantias", nombre: "Cesantías", dias: integral ? 0 : diasCesantias, valor: redondear(cesantias) },
      { id: "intereses", nombre: "Intereses sobre cesantías", dias: integral ? 0 : diasCesantias, valor: redondear(intereses) },
      { id: "prima", nombre: "Prima de servicios", dias: integral ? 0 : diasPrima, valor: redondear(prima) },
      { id: "vacaciones", nombre: "Vacaciones pendientes", dias: Math.round(diasVacPendientes * 100) / 100, valor: redondear(vacaciones) }
    ];
    if (datos.motivo === "sin_justa_causa")
      conceptos.push({ id: "indemnizacion", nombre: "Indemnización por despido sin justa causa", dias: Math.round(diasIndem * 100) / 100, valor: redondear(indemnizacion) });

    var totalDevengado = conceptos.reduce(function (s, c) { return s + c.valor; }, 0);
    var descuentos = [
      { id: "salud", nombre: "Aporte a salud (4 %)", valor: redondear(descSalud) },
      { id: "pension", nombre: "Aporte a pensión (4 %)", valor: redondear(descPension) }
    ];
    var totalDescuentos = descuentos.reduce(function (s, c) { return s + c.valor; }, 0);

    return {
      ok: true,
      anioValores: cfg.anio,
      valores: V,
      tieneAuxilio: tieneAuxilio,
      diasTotales: diasTotales,
      periodoCesantias: { desde: inicioCes, dias: diasCesantias },
      periodoPrima: { desde: inicioPri, dias: diasPrima },
      basePrestaciones: basePrestaciones,
      conceptos: conceptos,
      descuentos: descuentos,
      totalDevengado: totalDevengado,
      totalDescuentos: totalDescuentos,
      totalNeto: totalDevengado - totalDescuentos,
      notaIndemnizacion: notaIndem,
      avisos: avisos
    };
  }

  function formatoCOP(n) {
    return "$" + Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }

  var api = { calcular: calcular, dias360: dias360, formatoCOP: formatoCOP };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.NF_LIQ = api;
})(this);
