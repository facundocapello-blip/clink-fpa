# clink-fpa

## Continuidad

- Fecha y herramienta: 2026-12-07 · Codex.
- Rama de trabajo: `main`.
- Publicado: GitHub Pages desde `main`. Despliegue de `61c9f0d` exitoso. HTML público cotejado con el commit, SHA-256 `f9e260694bbbe705c9d87c0984ac9389ff09255588fd062bd2bbb3a05c6796b9`.
- Reversión: `estable-20261207` apunta a la versión pública anterior `9a2d59d`.
- Commit base: `7183281`.
- Sin commitear: nada.
- En curso: ninguno.
- Trabajo local: Budget oficial fijo, conversión explícita de exposición local, RECPAM e impuesto estimados, consolidado antes de eliminaciones, entrada validada, sensibilidad accesible con teclado y P&L en moneda local ajustado para escritorio compacto.
- Pruebas de entrega: 920 comparaciones de la versión pública original. En Edge/Chromium y WebKit se aprobaron, por motor, 1.136 comparaciones base en Python, 1.600 celdas de sensibilidad, 320 encabezados, 1.280 comparaciones de moneda, márgenes, Δ y centros, y 1.904 importes de grupos de países. Pasaron 34 controles funcionales por motor. PDF renderizado y revisado en una página.
- Pruebas de publicación: HTTPS 200, HTML cotejado con Git, 34 controles funcionales y verificación integral aprobados en Edge contra GitHub Pages, sin errores de consola.
- Entregables: `docs/AUDITORIA-FINANCIERA.md`, `docs/LISTA-VERIFICACION.md` y `output/pdf/resumen-auditoria-clink-fpa.pdf`.
- Pendientes: calibración con datos contables de empresa, validación fiscal y de tasas, y verificación en teléfono físico.
- Próxima tarea: calibrar supuestos del Budget con datos de empresa cuando estén disponibles.
