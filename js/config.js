/*
 * Valores legales por año. ACTUALIZAR cada diciembre/enero cuando el Gobierno
 * publique el decreto del salario mínimo y el auxilio de transporte.
 *
 * Fuentes 2026:
 *  - Decretos 1469 y 1470 del 29 de diciembre de 2025 (SMMLV y auxilio de transporte).
 *  - Ley 2466 de 2025 (reforma laboral): recargos y jornada nocturna.
 *  - Ley 2101 de 2021: reducción gradual de la jornada.
 */
(function (root) {
  var VALORES = {
    2026: {
      smmlv: 1750905,
      auxilioTransporte: 249095,
      jornadaSemanal: 42,        // desde el 15 de julio de 2026 (44 h antes de esa fecha)
      recargoNocturno: 0.35,     // trabajo nocturno de 7:00 p. m. a 6:00 a. m.
      recargoDominical: 0.90,    // desde el 1 de julio de 2026 (80 % antes); 100 % desde el 1 de julio de 2027
      fuente: "Decretos 1469 y 1470 de 2025"
    }
  };

  function valoresPara(anio) {
    if (VALORES[anio]) return { anio: anio, provisional: false, v: VALORES[anio] };
    var anios = Object.keys(VALORES).map(Number).sort(function (a, b) { return a - b; });
    var ultimo = anios[anios.length - 1];
    var usado = anio > ultimo ? ultimo : anios[0];
    return { anio: usado, provisional: true, v: VALORES[usado] };
  }

  var api = { VALORES: VALORES, valoresPara: valoresPara };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.NF_CONFIG = api;
})(this);
