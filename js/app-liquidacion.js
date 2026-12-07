/* Interfaz de la calculadora de liquidación. Todo se calcula en el navegador: no se envía ningún dato. */
(function () {
  var form = document.getElementById("form-liquidacion");
  if (!form) return;
  var salida = document.getElementById("resultado");
  var $ = function (id) { return document.getElementById(id); };
  var cop = NF_LIQ.formatoCOP;
  var diasEditados = false;

  function numero(v) { return Number(String(v || "").replace(/[^\d]/g, "")) || 0; }

  // Formato de miles mientras se escribe en los campos de dinero
  Array.prototype.forEach.call(document.querySelectorAll("input[data-dinero]"), function (inp) {
    inp.addEventListener("input", function () {
      var n = numero(inp.value);
      inp.value = n ? n.toLocaleString("es-CO") : "";
    });
  });

  function actualizarVisibilidad() {
    var tipo = $("tipoContrato").value;
    var motivo = $("motivo").value;
    $("campo-fin").classList.toggle("oculto", !(tipo === "fijo" || tipo === "obra"));
    $("label-fin").textContent = tipo === "obra" ? "Fecha estimada de terminación de la obra" : "Fecha de terminación pactada";
    $("aviso-justa").classList.toggle("oculto", motivo !== "justa_causa");
  }

  $("fechaRetiro").addEventListener("change", function () {
    if (!diasEditados && this.value) $("diasPendientes").value = Math.min(30, Number(this.value.split("-")[2]));
  });
  $("diasPendientes").addEventListener("input", function () { diasEditados = true; });
  $("tipoContrato").addEventListener("change", actualizarVisibilidad);
  $("motivo").addEventListener("change", actualizarVisibilidad);

  function leer() {
    return {
      fechaIngreso: $("fechaIngreso").value,
      fechaRetiro: $("fechaRetiro").value,
      salario: numero($("salario").value),
      variable: numero($("variable").value),
      salarioIntegral: $("integral").checked,
      auxilio: $("auxilio").value,
      diasSalarioPendiente: Number($("diasPendientes").value) || 0,
      diasVacacionesTomadas: Number($("vacTomadas").value) || 0,
      inicioCesantias: $("inicioCesantias").value || null,
      inicioPrima: $("inicioPrima").value || null,
      tipoContrato: $("tipoContrato").value,
      motivo: $("motivo").value,
      fechaFinPactada: $("fechaFin").value || null
    };
  }

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function pintar(r, datos) {
    if (!r.ok) {
      salida.innerHTML = '<div class="errores"><ul>' + r.errores.map(function (e) { return "<li>" + esc(e) + "</li>"; }).join("") + "</ul></div>";
      return;
    }
    var filas = r.conceptos.filter(function (c) { return c.valor > 0 || c.id === "cesantias" || c.id === "prima"; }).map(function (c) {
      var dias = c.dias ? '<br><span class="dias">' + String(c.dias).replace(".", ",") + " días</span>" : "";
      return "<tr><td>" + esc(c.nombre) + dias + '</td><td class="num">' + cop(c.valor) + "</td></tr>";
    }).join("");
    var desc = r.descuentos.filter(function (d) { return d.valor > 0; }).map(function (d) {
      return "<tr><td>" + esc(d.nombre) + '</td><td class="num">−' + cop(d.valor) + "</td></tr>";
    }).join("");
    var avisos = r.avisos.slice();
    if (r.notaIndemnizacion) avisos.unshift(r.notaIndemnizacion);

    salida.innerHTML =
      '<div class="solo-impresion"><h2>Liquidación de contrato de trabajo</h2><p>Del ' + esc(datos.fechaIngreso) + " al " + esc(datos.fechaRetiro) +
      " · Salario " + cop(datos.salario) + " · Valores legales " + r.anioValores + "</p></div>" +
      '<div class="total"><small>Total a recibir (neto aproximado)</small><strong>' + cop(r.totalNeto) + "</strong></div>" +
      '<table class="desglose"><thead><tr><th>Concepto</th><th class="num">Valor</th></tr></thead><tbody>' +
      filas +
      '<tr class="subtotal"><td>Total devengado</td><td class="num">' + cop(r.totalDevengado) + "</td></tr>" +
      desc +
      '<tr class="neto"><td>Neto a pagar</td><td class="num">' + cop(r.totalNeto) + "</td></tr>" +
      "</tbody></table>" +
      '<p class="dias">Tiempo total trabajado: ' + r.diasTotales + " días · Auxilio de transporte: " + (r.tieneAuxilio ? "sí (" + cop(r.valores.auxilioTransporte) + ")" : "no") +
      " · Base de prestaciones: " + cop(r.basePrestaciones) + "</p>" +
      (avisos.length ? '<div class="avisos"><ul>' + avisos.map(function (a) { return "<li>" + esc(a) + "</li>"; }).join("") + "</ul></div>" : "") +
      '<div class="acciones no-imprimir"><button type="button" class="boton secundario" onclick="window.print()">Imprimir o guardar en PDF</button></div>' +
      '<p class="nota-legal">Cálculo orientativo con las normas del Código Sustantivo del Trabajo y los valores legales de ' + r.anioValores +
      ". No reemplaza la asesoría de un abogado laboral ni del Ministerio del Trabajo.</p>";
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var datos = leer();
    pintar(NF_LIQ.calcular(datos), datos);
    if (window.innerWidth < 860) salida.scrollIntoView({ behavior: "smooth", block: "start" });
  });

  actualizarVisibilidad();
})();
