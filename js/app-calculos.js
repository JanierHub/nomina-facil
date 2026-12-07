/* Interfaz de las calculadoras de prima, cesantías, vacaciones y horas extra. Todo ocurre en el navegador. */
(function () {
  var cop = NF_LIQ.formatoCOP;
  var $ = function (id) { return document.getElementById(id); };
  function num(v) { return Number(String(v || "").replace(/[^\d]/g, "")) || 0; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function val(id) { var e = $(id); return e ? e.value : ""; }

  Array.prototype.forEach.call(document.querySelectorAll("input[data-dinero]"), function (inp) {
    inp.addEventListener("input", function () { var n = num(inp.value); inp.value = n ? n.toLocaleString("es-CO") : ""; });
  });

  function error(msg) { return '<div class="errores">' + esc(msg) + "</div>"; }
  function total(etiqueta, valor) { return '<div class="total"><small>' + esc(etiqueta) + "</small><strong>" + cop(valor) + "</strong></div>"; }
  function tabla(filas) {
    return '<table class="desglose"><tbody>' + filas.map(function (f) {
      return "<tr" + (f[2] ? ' class="' + f[2] + '"' : "") + "><td>" + f[0] + '</td><td class="num">' + f[1] + "</td></tr>";
    }).join("") + "</tbody></table>";
  }
  function pie() {
    return '<div class="acciones no-imprimir"><button type="button" class="boton secundario" onclick="window.print()">Imprimir o guardar en PDF</button></div>' +
      '<p class="nota-legal">Cálculo orientativo con la normativa laboral colombiana vigente. No reemplaza la asesoría profesional.</p>';
  }
  function enlazar(formId, fn) {
    var f = $(formId); if (!f) return;
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var out = $("resultado");
      out.innerHTML = fn();
      if (window.innerWidth < 860) out.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  enlazar("form-prima", function () {
    var r = NF_CALC.prima({ salario: num(val("salario")), variable: num(val("variable")), auxilio: val("auxilio"), semestre: val("semestre"), fechaIngreso: val("fechaIngreso") || null, fechaCorte: val("fechaCorte") || null });
    if (!r.ok) return error(r.error);
    return total("Prima de servicios", r.valor) + tabla([
      ["Días trabajados en el semestre", r.dias],
      ["Periodo", r.desde + " a " + r.hasta],
      ["Base (salario" + (r.tieneAuxilio ? " + auxilio de transporte" : "") + ")", cop(r.base)],
      ["Fecha límite de pago", r.fechaPago]
    ]) + pie();
  });

  enlazar("form-cesantias", function () {
    var r = NF_CALC.cesantias({ salario: num(val("salario")), variable: num(val("variable")), auxilio: val("auxilio"), anio: val("anio"), fechaIngreso: val("fechaIngreso") || null, fechaCorte: val("fechaCorte") || null });
    if (!r.ok) return error(r.error);
    return total("Cesantías + intereses", r.cesantias + r.intereses) + tabla([
      ["Cesantías", cop(r.cesantias)],
      ["Intereses sobre cesantías (12 % anual)", cop(r.intereses)],
      ["Días trabajados en el año", r.dias],
      ["Base (salario" + (r.tieneAuxilio ? " + auxilio de transporte" : "") + ")", cop(r.base)],
      ["Consignación al fondo, a más tardar", r.consignacion],
      ["Pago de intereses al trabajador, a más tardar", r.pagoIntereses]
    ]) + pie();
  });

  enlazar("form-vacaciones", function () {
    var r = NF_CALC.vacaciones({ salario: num(val("salario")), fechaIngreso: val("fechaIngreso"), fechaCorte: val("fechaCorte"), diasTomados: val("diasTomados") });
    if (!r.ok) return error(r.error);
    var html = total("Valor de las vacaciones pendientes", r.valor) + tabla([
      ["Días trabajados", r.diasTrabajados],
      ["Días de vacaciones causados", String(r.causados).replace(".", ",")],
      ["Días pendientes", String(r.pendientes).replace(".", ",")],
      ["Valor por día (salario ÷ 30)", cop(r.valorDia)]
    ]);
    if (r.puedeAcumular) html += '<div class="avisos">Tienes más de dos periodos pendientes. La ley permite acumular hasta dos años de vacaciones; revisa con tu empleador cuándo disfrutarlas.</div>';
    return html + pie();
  });

  enlazar("form-horas", function () {
    var horas = {};
    NF_CALC.TIPOS_HORA.forEach(function (t) { horas[t.id] = val("h-" + t.id); });
    var r = NF_CALC.horas({ salario: num(val("salario")), fecha: val("fecha") || "2026-12-01", horas: horas });
    if (!r.ok) return error(r.error);
    var filas = r.filas.filter(function (f) { return f.horas > 0; }).map(function (f) {
      return [esc(f.nombre) + '<br><span class="dias">' + String(f.horas).replace(".", ",") + " h × " + cop(f.valorUnitario) + " (factor " + String(f.factor).replace(".", ",") + ")</span>", cop(f.valor)];
    });
    if (!filas.length) filas.push(["Ingresa al menos una cantidad de horas", "—"]);
    var html = total("Total a pagar por horas extra y recargos", r.total) + tabla(filas) +
      '<p class="dias">Valor hora ordinaria: ' + cop(r.valorHora) + " (salario ÷ " + r.reglas.divisor + " horas, jornada de " + r.reglas.jornada + " horas semanales) · Recargo dominical: " + Math.round(r.reglas.dominical * 100) + " %</p>";
    if (r.avisos.length) html += '<div class="avisos">' + r.avisos.map(esc).join("<br>") + "</div>";
    return html + pie();
  });
})();
