"""Genera las páginas HTML estáticas de Nómina Fácil (header y footer compartidos)."""
import json, os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMINIO = "https://nomina-facil-psi.vercel.app"   # cambiar cuando tengas dominio propio
CORREO = "janierfarid@gmail.com"              # cambiar por tu correo real
ACTUALIZADO = "5 de diciembre de 2026"
NAV = [("liquidacion/", "Liquidación"), ("prima/", "Prima"), ("cesantias/", "Cesantías"), ("horas-extra/", "Horas extra"), ("vacaciones/", "Vacaciones")]


def pagina(ruta, titulo, descripcion, cuerpo, scripts="", jsonld=None, activa=None):
    nivel = ruta.count("/")
    pre = "../" * nivel
    canon = DOMINIO + "/" + ruta
    nav = "".join(
        f'<a href="{pre}{href}"{" aria-current=page" if href == activa else ""}>{txt}</a>' for href, txt in NAV)
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    html = f"""<!DOCTYPE html>
<html lang="es-CO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="es_CO">
<meta name="theme-color" content="#0f5c4a">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{pre}css/styles.css">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6552617333444528" crossorigin="anonymous"></script>
{ld}
</head>
<body>
<header class="cabecera">
  <div class="contenedor">
    <a class="logo" href="{pre or './'}"><span class="logo-marca">NF</span> Nómina Fácil</a>
    <nav class="nav" aria-label="Principal">{nav}</nav>
  </div>
</header>
<main>
{cuerpo}
</main>
<footer class="pie">
  <div class="contenedor">
    <div>© 2026 Nómina Fácil · Calculadoras laborales para Colombia.<br>Resultados orientativos; no constituyen asesoría legal.</div>
    <nav aria-label="Legal">
      <a href="{pre}valores-laborales-2026/">Valores 2026</a>
      <a href="{pre}sobre/">Sobre nosotros</a>
      <a href="{pre}contacto/">Contacto</a>
      <a href="{pre}privacidad/">Privacidad</a>
      <a href="{pre}terminos/">Términos de uso</a>
    </nav>
  </div>
</footer>
{scripts.replace("{pre}", pre)}
</body>
</html>
"""
    destino = os.path.join(RAIZ, ruta, "index.html") if ruta else os.path.join(RAIZ, "index.html")
    if ruta == "404":
        destino = os.path.join(RAIZ, "404.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        f.write(html)


# ---------------------------------------------------------------- Inicio
pagina("", "Nómina Fácil · Calculadoras laborales gratis para Colombia (2026)",
       "Calcula gratis tu liquidación, cesantías, prima y vacaciones con los valores legales de 2026 en Colombia. Sin registro y sin enviar tus datos.",
       """
<section class="heroe">
  <div class="contenedor">
    <span class="etiqueta">Actualizado con el salario mínimo 2026</span>
    <h1>Calcula tu liquidación laboral en Colombia en un minuto</h1>
    <p class="bajada">Cesantías, intereses, prima, vacaciones e indemnización con las fórmulas del Código Sustantivo del Trabajo. Gratis, sin registro y sin que tus datos salgan de tu dispositivo.</p>
    <a class="boton" href="liquidacion/">Calcular mi liquidación</a>
  </div>
</section>
<section class="contenedor">
  <h2>Herramientas</h2>
  <div class="rejilla">
    <div class="tarjeta"><h3>Liquidación de contrato</h3><p>Lo que te deben pagar al terminar el contrato, con o sin justa causa.</p><a href="liquidacion/">Abrir calculadora →</a></div>
    <div class="tarjeta"><h3>Valores laborales 2026</h3><p>Salario mínimo, auxilio de transporte, jornada y recargos vigentes.</p><a href="valores-laborales-2026/">Ver valores →</a></div>
    <div class="tarjeta"><h3>Prima de servicios</h3><p>Cuánto te pagan en junio y diciembre, completa o proporcional.</p><a href="prima/">Calcular prima →</a></div>
    <div class="tarjeta"><h3>Cesantías e intereses</h3><p>Lo que deben consignar a tu fondo y los intereses del 12 %.</p><a href="cesantias/">Calcular cesantías →</a></div>
    <div class="tarjeta"><h3>Horas extra y recargos</h3><p>Nocturnas, dominicales y festivos con la jornada de 42 horas.</p><a href="horas-extra/">Calcular horas →</a></div>
    <div class="tarjeta"><h3>Vacaciones</h3><p>Días acumulados y cuánto valen si te las pagan en dinero.</p><a href="vacaciones/">Calcular vacaciones →</a></div>
    <div class="tarjeta"><h3>Nómina de empleada doméstica</h3><p>Pago mensual, aportes y prestaciones para hogares empleadores.</p><span class="pronto">Próximamente</span></div>
  </div>
  <div class="tarjeta" style="margin-bottom:48px">
    <h3>¿Por qué confiar en estos cálculos?</h3>
    <p>Usamos las fórmulas de la ley laboral colombiana y los valores oficiales publicados por decreto. Cada página explica cómo se obtiene cada cifra, para que puedas revisarla tú mismo. Si encuentras un error, <a href="contacto/">escríbenos</a> y lo corregimos.</p>
  </div>
</section>
""", jsonld={"@context": "https://schema.org", "@type": "WebSite", "name": "Nómina Fácil", "url": DOMINIO + "/", "inLanguage": "es-CO"})

# ---------------------------------------------------------------- Calculadora de liquidación
FAQ = [
    ("¿Me deben pagar liquidación si renuncio?",
     "Sí. Al terminar el contrato, por cualquier motivo, el empleador debe pagar el salario pendiente, las cesantías y sus intereses, la prima proporcional y las vacaciones no disfrutadas. Lo único que no recibes al renunciar es la indemnización, que solo procede cuando el empleador termina el contrato sin justa causa."),
    ("¿El auxilio de transporte se incluye en la liquidación?",
     "Sí, para quienes ganan hasta dos salarios mínimos: se suma a la base de las cesantías, sus intereses y la prima. No se incluye en las vacaciones ni en la indemnización."),
    ("¿En cuánto tiempo deben pagarme la liquidación?",
     "La ley exige pagarla al terminar el contrato. Si el empleador se demora sin justificación, el artículo 65 del Código Sustantivo del Trabajo prevé una indemnización moratoria a favor del trabajador."),
    ("¿Por qué el total puede ser distinto al que me entrega la empresa?",
     "Pueden influir pagos variables (horas extra, comisiones), periodos de cesantías o prima que ya te pagaron, vacaciones tomadas o descuentos autorizados por ti. Usa los ajustes avanzados de la calculadora para reflejar tu caso y, si la diferencia persiste, pide a la empresa el detalle de cada concepto."),
    ("¿Se descuenta salud y pensión de la liquidación?",
     "Solo del salario pendiente del último periodo. Las cesantías, sus intereses, la prima, las vacaciones compensadas y la indemnización no tienen descuentos de seguridad social."),
]
faq_html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}

pagina("liquidacion/", "Calculadora de liquidación laboral 2026 Colombia · Gratis",
       "Calcula tu liquidación de contrato en Colombia: cesantías, intereses, prima, vacaciones e indemnización con salario mínimo 2026 ($1.750.905). Gratis y sin registro.",
       f"""
<section class="heroe" style="padding-bottom:16px">
  <div class="contenedor">
    <span class="etiqueta">Valores legales 2026</span>
    <h1>Calculadora de liquidación laboral</h1>
    <p class="bajada">Ingresa los datos de tu contrato y obtén el detalle de lo que te deben pagar. El cálculo se hace en tu navegador: no guardamos ni enviamos tu información.</p>
  </div>
</section>
<div class="contenedor">
  <div class="calc">
    <form class="panel" id="form-liquidacion" novalidate>
      <h2 id="formulario">Datos del contrato</h2>
      <fieldset>
        <legend>Fechas</legend>
        <div class="fila">
          <div class="campo"><label for="fechaIngreso">Fecha de ingreso</label><input type="date" id="fechaIngreso" required></div>
          <div class="campo"><label for="fechaRetiro">Fecha de retiro</label><input type="date" id="fechaRetiro" required><span class="ayuda">Último día trabajado.</span></div>
        </div>
      </fieldset>
      <fieldset>
        <legend>Salario</legend>
        <div class="fila">
          <div class="campo"><label for="salario">Salario básico mensual</label><input id="salario" inputmode="numeric" data-dinero placeholder="1.750.905" required></div>
          <div class="campo"><label for="variable">Promedio mensual variable</label><input id="variable" inputmode="numeric" data-dinero placeholder="0"><span class="ayuda">Horas extra, recargos o comisiones habituales. Déjalo en 0 si no aplica.</span></div>
        </div>
        <div class="fila">
          <div class="campo"><label for="auxilio">Auxilio de transporte</label>
            <select id="auxilio"><option value="auto">Automático (hasta 2 salarios mínimos)</option><option value="si">Sí lo recibía</option><option value="no">No lo recibía</option></select></div>
          <div class="campo" style="align-self:center"><label class="check"><input type="checkbox" id="integral"> Salario integral</label></div>
        </div>
      </fieldset>
      <fieldset>
        <legend>Terminación</legend>
        <div class="fila">
          <div class="campo"><label for="tipoContrato">Tipo de contrato</label>
            <select id="tipoContrato"><option value="indefinido">Término indefinido</option><option value="fijo">Término fijo</option><option value="obra">Obra o labor</option></select></div>
          <div class="campo"><label for="motivo">Motivo de terminación</label>
            <select id="motivo"><option value="renuncia">Renuncia del trabajador</option><option value="sin_justa_causa">Despido sin justa causa</option><option value="justa_causa">Despido con justa causa</option><option value="vencimiento">Vencimiento del plazo o fin de la obra</option></select></div>
        </div>
        <div class="campo oculto" id="campo-fin"><label for="fechaFin" id="label-fin">Fecha de terminación pactada</label><input type="date" id="fechaFin"><span class="ayuda">Se usa para calcular la indemnización si te despiden antes de esa fecha.</span></div>
        <p class="ayuda oculto" id="aviso-justa" style="font-size:.85rem;color:var(--gris)">Con justa causa no hay indemnización, pero sí debes recibir salario pendiente, prestaciones y vacaciones.</p>
      </fieldset>
      <fieldset>
        <legend>Pendientes</legend>
        <div class="fila">
          <div class="campo"><label for="diasPendientes">Días de salario sin pagar</label><input type="number" id="diasPendientes" min="0" max="30" value="0"><span class="ayuda">Días del último mes que aún no te han pagado.</span></div>
          <div class="campo"><label for="vacTomadas">Días de vacaciones ya tomados</label><input type="number" id="vacTomadas" min="0" value="0"><span class="ayuda">En todo el contrato (disfrutados o pagados).</span></div>
        </div>
        <details>
          <summary>Ajustes avanzados</summary>
          <p class="ayuda" style="font-size:.85rem;color:var(--gris)">Por defecto, las cesantías se cuentan desde el 1 de enero y la prima desde el inicio del semestre, porque se supone que los periodos anteriores ya se pagaron o consignaron. Cámbialo si no fue así.</p>
          <div class="fila">
            <div class="campo"><label for="inicioCesantias">Cesantías pendientes desde</label><input type="date" id="inicioCesantias"></div>
            <div class="campo"><label for="inicioPrima">Prima pendiente desde</label><input type="date" id="inicioPrima"></div>
          </div>
        </details>
      </fieldset>
      <button class="boton" type="submit" style="width:100%">Calcular liquidación</button>
    </form>
    <section class="panel resultado" aria-live="polite">
      <h2>Resultado</h2>
      <div id="resultado"><p class="vacio">Completa los datos y pulsa <strong>Calcular liquidación</strong>.</p></div>
    </section>
  </div>

  <div class="espacio-anuncio" aria-hidden="true"></div>

  <article class="articulo estrecho" style="margin-left:auto;margin-right:auto">
    <h2 style="margin-top:0">Cómo se calcula la liquidación de un contrato de trabajo en Colombia</h2>
    <p class="actualizado">Actualizado el {ACTUALIZADO} · Valores de 2026</p>
    <p>Cuando un contrato laboral termina, el empleador debe pagar todo lo que se le debe al trabajador hasta ese día. A ese pago se le llama <strong>liquidación</strong>. Lo que incluye no depende de quién decidió terminar el contrato, salvo la indemnización, que solo aparece en un despido sin justa causa.</p>

    <h3>Antes de calcular: dos reglas que usa la ley</h3>
    <p><strong>1. Los meses tienen 30 días y el año 360.</strong> Así, un año completo de trabajo son 360 días, y un mes de 31 días o un febrero completo cuentan como 30.</p>
    <p><strong>2. El auxilio de transporte solo entra en algunas prestaciones.</strong> Para quien gana hasta dos salarios mínimos (en 2026, hasta $3.501.810), el auxilio de $249.095 se suma a la base de las cesantías, sus intereses y la prima. No se suma para vacaciones ni para la indemnización.</p>

    <h3>Las fórmulas</h3>
    <table>
      <thead><tr><th>Concepto</th><th>Fórmula</th></tr></thead>
      <tbody>
        <tr><td>Salario pendiente</td><td>Salario ÷ 30 × días sin pagar</td></tr>
        <tr><td>Cesantías</td><td>(Salario + auxilio) × días del año trabajados ÷ 360</td></tr>
        <tr><td>Intereses sobre cesantías</td><td>Cesantías × días × 12 % ÷ 360</td></tr>
        <tr><td>Prima de servicios</td><td>(Salario + auxilio) × días del semestre trabajados ÷ 360</td></tr>
        <tr><td>Vacaciones</td><td>Salario ÷ 30 × días pendientes (se ganan 15 días hábiles por año)</td></tr>
      </tbody>
    </table>

    <h3>Ejemplo con salario mínimo 2026</h3>
    <p>Una persona entra el 1 de enero de 2026, gana el mínimo ($1.750.905), recibe auxilio de transporte y renuncia el 30 de junio de 2026, con el salario de junio ya pagado y sin haber tomado vacaciones. Trabajó 180 días.</p>
    <div class="formula">Base de prestaciones = 1.750.905 + 249.095 = 2.000.000<br>
Cesantías = 2.000.000 × 180 ÷ 360 = 1.000.000<br>
Intereses = 1.000.000 × 180 × 12 % ÷ 360 = 60.000<br>
Prima = 2.000.000 × 180 ÷ 360 = 1.000.000<br>
Vacaciones = 1.750.905 ÷ 30 × 7,5 = 437.726<br>
Total = 2.497.726</div>

    <h3>Indemnización por despido sin justa causa</h3>
    <p>Si el empleador termina el contrato sin una de las justas causas del artículo 62 del Código Sustantivo del Trabajo, además de la liquidación debe pagar una indemnización (artículo 64):</p>
    <table>
      <thead><tr><th>Contrato</th><th>Indemnización</th></tr></thead>
      <tbody>
        <tr><td>Indefinido, salario menor a 10 mínimos (menos de $17.509.050)</td><td>30 días de salario por el primer año y 20 días por cada año adicional, proporcional a las fracciones.</td></tr>
        <tr><td>Indefinido, salario de 10 mínimos o más</td><td>20 días por el primer año y 15 días por cada año adicional, proporcional.</td></tr>
        <tr><td>Término fijo</td><td>Los salarios del tiempo que faltaba para cumplir el plazo pactado.</td></tr>
        <tr><td>Obra o labor</td><td>Los salarios del tiempo que faltaba para terminar la obra, nunca menos de 15 días.</td></tr>
      </tbody>
    </table>
    <p>La calculadora no aplica el régimen de transición para trabajadores con más de 10 años de antigüedad al 27 de diciembre de 2002 ni las protecciones especiales (fuero de maternidad, salud o sindical). En esos casos consulta a un abogado laboral.</p>

    <h3>Preguntas frecuentes</h3>
    {faq_html}

    <p class="nota-legal">Fuentes: Código Sustantivo del Trabajo (arts. 64, 186, 249 y 306), Ley 52 de 1975, Ley 2466 de 2025, Decretos 1469 y 1470 de 2025. Este contenido es informativo y no reemplaza la asesoría profesional.</p>
  </article>
</div>
""",
       scripts='<script src="{pre}js/config.js"></script>\n<script src="{pre}js/liquidacion.js"></script>\n<script src="{pre}js/app-liquidacion.js"></script>',
       jsonld=faq_ld, activa="liquidacion/")

# ---------------------------------------------------------------- Valores 2026
pagina("valores-laborales-2026/", "Salario mínimo y valores laborales 2026 en Colombia",
       "Salario mínimo 2026 ($1.750.905), auxilio de transporte ($249.095), jornada de 42 horas, recargo nocturno y dominical vigentes en Colombia.",
       f"""
<div class="contenedor">
  <article class="articulo estrecho" style="margin:40px auto 48px">
    <h1>Valores laborales 2026 en Colombia</h1>
    <p class="actualizado">Actualizado el {ACTUALIZADO}</p>
    <p>Estos son los valores que usan nuestras calculadoras. Los actualizamos cada vez que el Gobierno publica un nuevo decreto o entra en vigor un cambio de la reforma laboral.</p>
    <table>
      <thead><tr><th>Concepto</th><th>Valor 2026</th></tr></thead>
      <tbody>
        <tr><td>Salario mínimo mensual (SMMLV)</td><td>$1.750.905</td></tr>
        <tr><td>Auxilio de transporte</td><td>$249.095</td></tr>
        <tr><td>Salario mínimo + auxilio</td><td>$2.000.000</td></tr>
        <tr><td>Salario mínimo diario</td><td>$58.363</td></tr>
        <tr><td>Tope para recibir auxilio de transporte (2 SMMLV)</td><td>$3.501.810</td></tr>
        <tr><td>Salario integral mínimo (13 SMMLV)</td><td>$22.761.765</td></tr>
        <tr><td>Tope de 10 SMMLV para la indemnización</td><td>$17.509.050</td></tr>
      </tbody>
    </table>
    <p>Fuente: Decretos 1469 y 1470 del 29 de diciembre de 2025. Los valores se mantienen para todo 2026.</p>

    <h2>Jornada y recargos (reforma laboral, Ley 2466 de 2025)</h2>
    <table>
      <thead><tr><th>Tema</th><th>Regla vigente</th></tr></thead>
      <tbody>
        <tr><td>Jornada máxima semanal</td><td>42 horas desde el 15 de julio de 2026 (antes, 44 horas). Máximo 8 horas al día.</td></tr>
        <tr><td>Trabajo nocturno</td><td>De 7:00 p. m. a 6:00 a. m., con recargo del 35 %.</td></tr>
        <tr><td>Recargo dominical y festivo</td><td>90 % desde el 1 de julio de 2026; sube al 100 % el 1 de julio de 2027.</td></tr>
        <tr><td>Horas extra</td><td>Máximo 2 al día y 12 a la semana.</td></tr>
      </tbody>
    </table>

    <h2>¿Cuándo cambian estos valores?</h2>
    <p>El salario mínimo y el auxilio de transporte se fijan cada diciembre para el año siguiente. Cuando salga el decreto para 2027, actualizaremos esta página y las calculadoras.</p>
    <p><a class="boton" href="../liquidacion/">Calcular mi liquidación</a></p>
  </article>
</div>
""", activa="valores-laborales-2026/")

# ---------------------------------------------------------------- Sobre
pagina("sobre/", "Sobre Nómina Fácil", "Quiénes somos y cómo hacemos las calculadoras laborales de Nómina Fácil.",
       f"""
<div class="contenedor">
  <article class="articulo estrecho" style="margin:40px auto 48px">
    <h1>Sobre Nómina Fácil</h1>
    <p>Nómina Fácil es un proyecto colombiano que reúne calculadoras laborales gratuitas para trabajadores, hogares que contratan empleadas domésticas y pequeños empleadores.</p>
    <p>Lo creó Janier Quiñones, estudiante de Ingeniería de Sistemas en Bogotá y técnico en asistencia administrativa del SENA, con un objetivo sencillo: que cualquier persona pueda revisar cuánto le corresponde por ley sin hojas de cálculo complicadas.</p>
    <h2>Cómo trabajamos</h2>
    <ul>
      <li>Usamos las fórmulas del Código Sustantivo del Trabajo y los valores fijados por decreto.</li>
      <li>Cada calculadora explica sus fórmulas para que puedas verificar el resultado.</li>
      <li>Los cálculos se hacen en tu navegador: no pedimos registro ni guardamos tus datos.</li>
      <li>Actualizamos los valores cada vez que cambia la norma.</li>
    </ul>
    <p>Los resultados son orientativos y no reemplazan la asesoría de un abogado laboral. Si encuentras un error, <a href="../contacto/">cuéntanos</a>.</p>
  </article>
</div>
""", activa="sobre/")

# ---------------------------------------------------------------- Contacto
pagina("contacto/", "Contacto · Nómina Fácil", "Escríbenos para reportar errores o sugerir nuevas calculadoras laborales.",
       f"""
<div class="contenedor">
  <article class="articulo estrecho" style="margin:40px auto 48px">
    <h1>Contacto</h1>
    <p>¿Encontraste un error en un cálculo, quieres sugerir una calculadora o tienes una propuesta? Escríbenos a:</p>
    <p style="font-size:1.2rem"><a href="mailto:{CORREO}">{CORREO}</a></p>
    <p>Respondemos en un plazo de 2 a 3 días hábiles. No damos asesoría jurídica sobre casos particulares; para eso te recomendamos acudir a un abogado laboral, a un consultorio jurídico universitario o al Ministerio del Trabajo.</p>
  </article>
</div>
""")

# ---------------------------------------------------------------- Privacidad
pagina("privacidad/", "Política de privacidad · Nómina Fácil", "Cómo Nómina Fácil trata la información de sus visitantes, cookies y publicidad.",
       f"""
<div class="contenedor">
  <article class="articulo estrecho" style="margin:40px auto 48px">
    <h1>Política de privacidad</h1>
    <p class="actualizado">Vigente desde el {ACTUALIZADO}</p>
    <h2>1. Responsable</h2>
    <p>Nómina Fácil, a cargo de Janier Quiñones, Bogotá, Colombia. Contacto: <a href="mailto:{CORREO}">{CORREO}</a>.</p>
    <h2>2. Datos que ingresas en las calculadoras</h2>
    <p>Los valores que escribes (fechas, salario, días) se procesan solo en tu navegador. No se envían a nuestros servidores, no se guardan y no los podemos ver.</p>
    <h2>3. Cookies y publicidad</h2>
    <p>Este sitio puede mostrar anuncios de Google AdSense. Google y sus socios usan cookies para mostrar anuncios según tus visitas a este y otros sitios. Puedes desactivar la publicidad personalizada en la <a href="https://adssettings.google.com" rel="noopener">configuración de anuncios de Google</a>. Más información en <a href="https://policies.google.com/technologies/ads" rel="noopener">cómo usa Google las cookies en publicidad</a>.</p>
    <p>También podemos usar herramientas de medición de tráfico que recogen datos agregados y anónimos (páginas visitadas, tipo de dispositivo, país).</p>
    <h2>4. Correos que nos envíes</h2>
    <p>Si nos escribes, usaremos tu correo solo para responderte. No lo compartimos con terceros.</p>
    <h2>5. Tus derechos</h2>
    <p>De acuerdo con la Ley 1581 de 2012 y sus decretos reglamentarios, puedes conocer, actualizar, rectificar y solicitar la supresión de tus datos personales escribiendo al correo de contacto. También puedes presentar quejas ante la Superintendencia de Industria y Comercio.</p>
    <h2>6. Cambios</h2>
    <p>Si cambiamos esta política, publicaremos la nueva versión en esta página con su fecha.</p>
  </article>
</div>
""")

# ---------------------------------------------------------------- Términos
pagina("terminos/", "Términos de uso · Nómina Fácil", "Condiciones de uso de las calculadoras laborales de Nómina Fácil.",
       f"""
<div class="contenedor">
  <article class="articulo estrecho" style="margin:40px auto 48px">
    <h1>Términos de uso</h1>
    <p class="actualizado">Vigentes desde el {ACTUALIZADO}</p>
    <p>Al usar Nómina Fácil aceptas estas condiciones.</p>
    <h2>Carácter informativo</h2>
    <p>Las calculadoras y artículos ofrecen resultados orientativos basados en la normativa laboral colombiana vigente y en los datos que tú ingresas. No constituyen asesoría jurídica, contable ni laboral, y no sustituyen la revisión de un profesional.</p>
    <h2>Responsabilidad</h2>
    <p>Hacemos lo posible por mantener las fórmulas y los valores correctos y actualizados, pero no garantizamos que estén libres de errores ni que se ajusten a todos los casos particulares (pactos especiales, convenciones colectivas, fueros, regímenes de transición). No somos responsables por decisiones tomadas solo con base en estos resultados.</p>
    <h2>Uso permitido</h2>
    <p>Puedes usar el sitio para fines personales o profesionales. No está permitido copiar el contenido de forma masiva ni intentar afectar su funcionamiento.</p>
    <h2>Contacto</h2>
    <p>Para dudas sobre estos términos escribe a <a href="mailto:{CORREO}">{CORREO}</a>.</p>
  </article>
</div>
""")

# ---------------------------------------------------------------- Calculadoras individuales
SCRIPTS_CALC = '<script src="{pre}js/config.js"></script>\n<script src="{pre}js/liquidacion.js"></script>\n<script src="{pre}js/calculos.js"></script>\n<script src="{pre}js/app-calculos.js"></script>'

CAMPO_SALARIO = """
        <div class="fila">
          <div class="campo"><label for="salario">Salario básico mensual</label><input id="salario" inputmode="numeric" data-dinero placeholder="1.750.905" required></div>
          <div class="campo"><label for="variable">Promedio mensual variable</label><input id="variable" inputmode="numeric" data-dinero placeholder="0"><span class="ayuda">Horas extra, recargos o comisiones habituales.</span></div>
        </div>
        <div class="campo"><label for="auxilio">Auxilio de transporte</label>
          <select id="auxilio"><option value="auto">Automático (hasta 2 salarios mínimos)</option><option value="si">Sí lo recibo</option><option value="no">No lo recibo</option></select></div>"""


def calc_page(ruta, titulo, desc, h1, bajada, form_id, campos, boton, articulo, faq):
    faq_html = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    cuerpo = f"""
<section class="heroe" style="padding-bottom:16px">
  <div class="contenedor">
    <span class="etiqueta">Valores legales 2026</span>
    <h1>{h1}</h1>
    <p class="bajada">{bajada}</p>
  </div>
</section>
<div class="contenedor">
  <div class="calc">
    <form class="panel" id="{form_id}" novalidate>
      <h2 id="formulario">Tus datos</h2>
      {campos}
      <button class="boton" type="submit" style="width:100%">{boton}</button>
    </form>
    <section class="panel resultado" aria-live="polite">
      <h2>Resultado</h2>
      <div id="resultado"><p class="vacio">Completa los datos y pulsa <strong>{boton}</strong>.</p></div>
    </section>
  </div>
  <div class="espacio-anuncio" aria-hidden="true"></div>
  <article class="articulo estrecho" style="margin-left:auto;margin-right:auto">
    <p class="actualizado">Actualizado el {ACTUALIZADO} · Valores de 2026</p>
    {articulo}
    <h3>Preguntas frecuentes</h3>
    {faq_html}
    <p style="margin-top:24px"><a href="../liquidacion/">¿Terminó tu contrato? Calcula la liquidación completa →</a></p>
  </article>
</div>
"""
    pagina(ruta, titulo, desc, cuerpo, scripts=SCRIPTS_CALC, jsonld=faq_ld, activa=ruta)


# Prima
calc_page("prima/", "Calculadora de prima de servicios 2026 Colombia · Junio y diciembre",
    "Calcula tu prima de servicios de junio o diciembre de 2026 en Colombia, completa o proporcional, con salario mínimo $1.750.905 y auxilio de transporte.",
    "Calculadora de prima de servicios", "Calcula cuánto te deben pagar de prima en junio o en diciembre, aunque no hayas trabajado el semestre completo.",
    "form-prima", f"""
      <fieldset><legend>Salario</legend>{CAMPO_SALARIO}</fieldset>
      <fieldset><legend>Periodo</legend>
        <div class="campo"><label for="semestre">Semestre</label>
          <select id="semestre"><option value="2026-2">Segundo semestre 2026 (pago en diciembre)</option><option value="2026-1">Primer semestre 2026 (pago en junio)</option></select></div>
        <div class="fila">
          <div class="campo"><label for="fechaIngreso">Fecha de ingreso (opcional)</label><input type="date" id="fechaIngreso"><span class="ayuda">Solo si entraste durante el semestre.</span></div>
          <div class="campo"><label for="fechaCorte">Fecha de corte (opcional)</label><input type="date" id="fechaCorte"><span class="ayuda">Si saliste antes de terminar el semestre.</span></div>
        </div>
      </fieldset>""", "Calcular prima",
    """<h2>Qué es la prima de servicios y cuándo se paga</h2>
    <p>La prima de servicios es una prestación social que el empleador paga a sus trabajadores: equivale a un mes de salario por año, dividido en dos pagos. El primero se paga a más tardar el 30 de junio y el segundo a más tardar el 20 de diciembre (artículo 306 del Código Sustantivo del Trabajo).</p>
    <p>Tienen derecho todos los trabajadores con contrato laboral, incluidas las empleadas del servicio doméstico, sin importar cuánto tiempo hayan trabajado: si fue menos del semestre, se paga en proporción a los días.</p>
    <h3>Fórmula</h3>
    <div class="formula">Prima = (salario + auxilio de transporte) × días trabajados en el semestre ÷ 360</div>
    <p>El auxilio de transporte se suma solo si ganas hasta dos salarios mínimos ($3.501.810 en 2026). Si tu salario varía cada mes, se usa el promedio del semestre.</p>
    <h3>Ejemplo</h3>
    <p>Con salario mínimo y el semestre completo: (1.750.905 + 249.095) × 180 ÷ 360 = <strong>$1.000.000</strong>. Si entraste el 1 de octubre, trabajaste 90 días y la prima es de $500.000.</p>""",
    [("¿Cuándo deben pagarme la prima de diciembre?", "A más tardar el 20 de diciembre. La de mitad de año se paga a más tardar el 30 de junio."),
     ("¿Me pagan prima si llevo pocos meses trabajando?", "Sí. Se paga proporcional a los días trabajados en el semestre, sin un mínimo de tiempo."),
     ("¿La prima tiene descuentos de salud y pensión?", "No. La prima de servicios no es salario, así que no se le descuentan aportes a seguridad social."),
     ("¿Quién no recibe prima?", "Los trabajadores con salario integral y quienes tienen contrato de prestación de servicios, porque este último no es un contrato laboral.")])

# Cesantías
calc_page("cesantias/", "Calculadora de cesantías e intereses 2026 Colombia",
    "Calcula tus cesantías e intereses sobre cesantías de 2026 en Colombia. Fechas de consignación y pago, con salario mínimo y auxilio de transporte.",
    "Calculadora de cesantías e intereses", "Calcula cuánto debe consignar tu empleador al fondo de cesantías y cuánto te debe pagar de intereses.",
    "form-cesantias", f"""
      <fieldset><legend>Salario</legend>{CAMPO_SALARIO}</fieldset>
      <fieldset><legend>Periodo</legend>
        <div class="campo"><label for="anio">Año</label><select id="anio"><option value="2026">2026</option></select></div>
        <div class="fila">
          <div class="campo"><label for="fechaIngreso">Fecha de ingreso (opcional)</label><input type="date" id="fechaIngreso"><span class="ayuda">Solo si entraste durante el año.</span></div>
          <div class="campo"><label for="fechaCorte">Fecha de corte (opcional)</label><input type="date" id="fechaCorte"><span class="ayuda">Si saliste antes del 31 de diciembre.</span></div>
        </div>
      </fieldset>""", "Calcular cesantías",
    """<h2>Cómo funcionan las cesantías</h2>
    <p>Las cesantías equivalen a un mes de salario por cada año trabajado. El empleador no te las entrega directamente cada año: las consigna en el fondo de cesantías que elijas a más tardar el 14 de febrero del año siguiente. Además, debe pagarte a ti, a más tardar el 31 de enero, unos intereses del 12 % anual sobre ese valor.</p>
    <h3>Fórmulas</h3>
    <div class="formula">Cesantías = (salario + auxilio de transporte) × días trabajados ÷ 360<br>Intereses = cesantías × días trabajados × 12 % ÷ 360</div>
    <h3>Ejemplo</h3>
    <p>Con salario mínimo durante todo 2026: cesantías de (1.750.905 + 249.095) × 360 ÷ 360 = <strong>$2.000.000</strong> e intereses de $240.000.</p>
    <h3>¿Puedo retirar mis cesantías?</h3>
    <p>Sí, en casos como terminación del contrato, compra o mejora de vivienda o pago de educación tuya, de tu pareja o de tus hijos. El fondo te pide soportes según el motivo.</p>""",
    [("¿Cuándo consignan las cesantías?", "A más tardar el 14 de febrero del año siguiente, en el fondo de cesantías que elegiste."),
     ("¿Cuándo pagan los intereses de cesantías?", "Directamente al trabajador, a más tardar el 31 de enero del año siguiente."),
     ("¿Qué pasa si no consignan a tiempo?", "El artículo 99 de la Ley 50 de 1990 prevé una sanción de un día de salario por cada día de retraso a favor del trabajador."),
     ("¿Las empleadas domésticas tienen cesantías?", "Sí, tienen derecho a cesantías e intereses igual que cualquier trabajador.")])

# Vacaciones
calc_page("vacaciones/", "Calculadora de vacaciones 2026 Colombia · Días y valor",
    "Calcula cuántos días de vacaciones tienes acumulados y cuánto valen en dinero en Colombia (15 días hábiles por año). Gratis y sin registro.",
    "Calculadora de vacaciones", "Calcula cuántos días de vacaciones has acumulado y cuánto valen si te los pagan en dinero.",
    "form-vacaciones", """
      <fieldset><legend>Datos</legend>
        <div class="campo"><label for="salario">Salario básico mensual</label><input id="salario" inputmode="numeric" data-dinero placeholder="1.750.905" required><span class="ayuda">Sin auxilio de transporte ni horas extra.</span></div>
        <div class="fila">
          <div class="campo"><label for="fechaIngreso">Fecha de ingreso</label><input type="date" id="fechaIngreso" required></div>
          <div class="campo"><label for="fechaCorte">Fecha de corte</label><input type="date" id="fechaCorte" required><span class="ayuda">Hoy o la fecha de retiro.</span></div>
        </div>
        <div class="campo"><label for="diasTomados">Días de vacaciones ya tomados</label><input type="number" id="diasTomados" min="0" value="0"></div>
      </fieldset>""", "Calcular vacaciones",
    """<h2>Cuántos días de vacaciones te corresponden</h2>
    <p>Por cada año de trabajo tienes derecho a 15 días hábiles de vacaciones remuneradas (artículo 186 del Código Sustantivo del Trabajo). Si trabajaste menos de un año, los días se causan en proporción: 1,25 días por cada mes.</p>
    <h3>Fórmula</h3>
    <div class="formula">Días causados = días trabajados × 15 ÷ 360<br>Valor = salario ÷ 30 × días pendientes</div>
    <p>Para las vacaciones no se suma el auxilio de transporte ni las horas extra. Si tu salario es variable, se usa el promedio del último año.</p>
    <h3>¿Se pueden pagar en dinero?</h3>
    <p>Durante el contrato, solo se puede compensar en dinero hasta la mitad de las vacaciones y por acuerdo escrito. Al terminar el contrato, todas las vacaciones no disfrutadas se pagan en la liquidación.</p>""",
    [("¿Cuántos días de vacaciones me dan al año?", "15 días hábiles por cada año trabajado. Los domingos y festivos no se cuentan dentro de esos 15 días."),
     ("¿Puedo acumular vacaciones?", "Sí, hasta dos años, por acuerdo con el empleador. Algunos casos especiales permiten hasta cuatro años."),
     ("¿Me pagan las vacaciones si renuncio?", "Sí. Las vacaciones pendientes se pagan en la liquidación, sin importar el motivo de terminación."),
     ("¿Las vacaciones tienen descuentos?", "Cuando las disfrutas, sí se descuentan salud y pensión. Cuando se compensan en dinero al terminar el contrato, no.")])

# Horas extra
filas_horas = "".join(
    f'<div class="campo"><label for="h-{i}">{n}</label><input type="number" id="h-{i}" min="0" step="0.5" value="0"></div>'
    for i, n in [("extraDiurna", "Horas extra diurnas"), ("extraNocturna", "Horas extra nocturnas"),
                 ("recargoNocturno", "Horas ordinarias de noche (recargo nocturno)"), ("dominicalDiurna", "Horas ordinarias en domingo o festivo (día)"),
                 ("dominicalNocturna", "Horas ordinarias en domingo o festivo (noche)"), ("extraDominicalDiurna", "Horas extra en domingo o festivo (día)"),
                 ("extraDominicalNocturna", "Horas extra en domingo o festivo (noche)")])
calc_page("horas-extra/", "Calculadora de horas extra y recargos 2026 Colombia · Jornada 42 horas",
    "Calcula horas extra, recargo nocturno, dominical y festivo en Colombia con la jornada de 42 horas y el recargo dominical del 90 % (2026).",
    "Calculadora de horas extra y recargos", "Calcula cuánto te deben pagar por horas extra, trabajo nocturno, dominicales y festivos con las reglas de la reforma laboral.",
    "form-horas", f"""
      <fieldset><legend>Salario y periodo</legend>
        <div class="fila">
          <div class="campo"><label for="salario">Salario básico mensual</label><input id="salario" inputmode="numeric" data-dinero placeholder="1.750.905" required></div>
          <div class="campo"><label for="fecha">Fecha en que trabajaste las horas</label><input type="date" id="fecha" value="2026-12-01"><span class="ayuda">Define la jornada y el recargo dominical vigentes.</span></div>
        </div>
      </fieldset>
      <fieldset><legend>Horas trabajadas</legend><div class="fila">{filas_horas}</div></fieldset>""", "Calcular horas",
    """<h2>Cómo se calcula el valor de la hora</h2>
    <p>Primero se saca el valor de la hora ordinaria dividiendo el salario mensual entre las horas de la jornada del mes. Desde el 15 de julio de 2026 la jornada máxima es de 42 horas semanales, por lo que el divisor es 210 horas (antes era 220).</p>
    <div class="formula">Hora ordinaria = salario ÷ 210<br>Con salario mínimo: 1.750.905 ÷ 210 = $8.338</div>
    <h3>Recargos vigentes</h3>
    <table>
      <thead><tr><th>Tipo</th><th>Se paga</th></tr></thead>
      <tbody>
        <tr><td>Hora extra diurna (6:00 a. m. a 7:00 p. m.)</td><td>Hora ordinaria + 25 %</td></tr>
        <tr><td>Hora extra nocturna (7:00 p. m. a 6:00 a. m.)</td><td>Hora ordinaria + 75 %</td></tr>
        <tr><td>Recargo nocturno (hora ordinaria de noche)</td><td>35 % adicional</td></tr>
        <tr><td>Recargo dominical o festivo</td><td>90 % adicional desde el 1 de julio de 2026 (100 % desde julio de 2027)</td></tr>
        <tr><td>Hora extra dominical diurna</td><td>Hora ordinaria + 25 % + 90 %</td></tr>
        <tr><td>Hora extra dominical nocturna</td><td>Hora ordinaria + 75 % + 90 %</td></tr>
      </tbody>
    </table>
    <p>En los recargos sobre horas ordinarias se paga solo el porcentaje adicional, porque la hora ya está incluida en el salario. En las horas extra se paga la hora completa más el recargo. La ley permite máximo 2 horas extra al día y 12 a la semana.</p>""",
    [("¿Desde qué hora se paga recargo nocturno?", "Desde las 7:00 p. m. hasta las 6:00 a. m., por la reforma laboral (Ley 2466 de 2025). Antes empezaba a las 9:00 p. m."),
     ("¿Cuánto es el recargo dominical en 2026?", "90 % desde el 1 de julio de 2026. Antes de esa fecha era 80 % y desde el 1 de julio de 2027 será 100 %."),
     ("¿Cuánto vale la hora extra diurna con salario mínimo?", "Desde el 15 de julio de 2026, unos $10.422: la hora ordinaria de $8.338 más el 25 %."),
     ("¿Las horas extra cuentan para la prima y las cesantías?", "Sí, si son habituales forman parte del salario y entran en la base de prestaciones sociales.")])


# ---------------------------------------------------------------- 404
pagina("404", "Página no encontrada · Nómina Fácil", "La página que buscas no existe.",
       """
<section class="heroe"><div class="contenedor">
  <h1>No encontramos esta página</h1>
  <p class="bajada">Puede que la dirección esté mal escrita o que la hayamos movido.</p>
  <a class="boton" href="/">Ir al inicio</a>
</div></section>
""")

# ---------------------------------------------------------------- SEO y extras
rutas = ["", "liquidacion/", "prima/", "cesantias/", "horas-extra/", "vacaciones/", "valores-laborales-2026/", "sobre/", "contacto/", "privacidad/", "terminos/"]
with open(os.path.join(RAIZ, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for r in rutas:
        f.write(f"  <url><loc>{DOMINIO}/{r}</loc><lastmod>2026-12-05</lastmod></url>\n")
    f.write("</urlset>\n")
with open(os.path.join(RAIZ, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMINIO}/sitemap.xml\n")
with open(os.path.join(RAIZ, "favicon.svg"), "w", encoding="utf-8") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0f5c4a"/><text x="32" y="42" font-family="Arial,sans-serif" font-size="28" font-weight="700" fill="#fff" text-anchor="middle">NF</text></svg>')
print("ok")
