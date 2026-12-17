![Nomina Facil](https://raw.githubusercontent.com/JanierHub/JanierHub/main/assets/nomina-facil.svg)

# Nómina Fácil

Calculadoras laborales gratuitas para Colombia. Sitio estático (HTML + CSS + JavaScript), sin registro y sin backend: todos los cálculos se hacen en el navegador del visitante.

## Estructura

```
index.html                  Inicio
liquidacion/                Calculadora de liquidación + guía + preguntas frecuentes
prima/ cesantias/ vacaciones/ horas-extra/   Calculadoras individuales con guía
valores-laborales-2026/     Salario mínimo, auxilio, jornada y recargos
sobre/ contacto/ privacidad/ terminos/   Páginas que exige AdSense
js/config.js                VALORES LEGALES POR AÑO (actualizar cada diciembre)
js/liquidacion.js           Motor de cálculo (funciones puras)
js/app-liquidacion.js       Interfaz de la calculadora de liquidación
js/calculos.js              Motor de prima, cesantías, vacaciones y horas extra
js/app-calculos.js          Interfaz de esas cuatro calculadoras
tests/                      Pruebas (node tests/liquidacion.test.js y node tests/calculos.test.js)
herramientas/generar_paginas.py   Genera los HTML con encabezado y pie comunes
```

## Trabajar en VS Code

1. Descomprime la carpeta y ábrela en VS Code (`Archivo > Abrir carpeta`).
2. Instala la extensión **Live Server** y haz clic derecho en `index.html` > *Open with Live Server*.
3. Pruebas de los cálculos: `node tests/liquidacion.test.js` (requiere Node.js).

## Antes de publicar (obligatorio)

En `herramientas/generar_paginas.py` cambia:
- `CORREO` → tu correo real de contacto.
- `DOMINIO` → la URL que te dé Vercel (o tu dominio propio).

Luego ejecuta `python herramientas/generar_paginas.py`.
Ojo: ese script sobrescribe los HTML. Si prefieres editar los HTML a mano, ya no lo vuelvas a ejecutar.

## Publicar gratis

1. Crea un repositorio en GitHub y sube la carpeta:
   ```
   git init
   git add .
   git commit -m "Nómina Fácil: primera versión"
   git branch -M main
   git remote add origin https://github.com/TU-USUARIO/nomina-facil.git
   git push -u origin main
   ```
2. Entra a vercel.com con tu cuenta de GitHub > *Add New Project* > elige el repositorio > *Deploy*. No necesita configuración.
3. Registra el sitio en Google Search Console y envía `sitemap.xml`.
4. Cuando tengas varias páginas de contenido, solicita Google AdSense y pega su etiqueta donde indica el comentario en el `<head>`. Después agrega el archivo `ads.txt` que te den.

## Actualizar valores cada año

Cuando el Gobierno publique el decreto del salario mínimo (normalmente en diciembre), agrega el año nuevo en `js/config.js`, actualiza `valores-laborales-2026/` (o crea la página del nuevo año) y corre las pruebas.

## Alcance de la versión 1

Incluye: salario y auxilio pendientes, cesantías, intereses, prima, vacaciones, indemnización (art. 64 CST) para contratos indefinidos, a término fijo y por obra o labor, y salario integral.

No incluye todavía: régimen de transición de la Ley 789 de 2002, fueros especiales, Fondo de Solidaridad Pensional ni retención en la fuente. La página lo advierte al usuario.
