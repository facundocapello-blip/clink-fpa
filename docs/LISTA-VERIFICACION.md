# Lista de verificación financiera

**CLINK FP&A · 7 de diciembre de 2026**
Aplicación publicada en GitHub Pages y versión corregida probada por HTTP local. Importes en miles de USD, salvo tipos de cambio, factores y porcentajes. Cada celda de las tablas de P&L muestra **recálculo en Python / valor de la app**, ambos presentados a tres decimales en la versión local. El CSV publicado entrega importes enteros. [Sitio auditado](https://facundocapello-blip.github.io/clink-fpa/)

## Supuestos y cálculo manual

Los importes de base de `Mi Escala` son un presupuesto **en USD**, calibrado al tipo de cambio oficial del Budget. Las proporciones expuestas se aplican por separado a ingresos, COGS y OPEX. En la demo, las proporciones locales son 15% / 75% / 85% para Argentina y 90% / 80% / 90% para Chile y Ecuador. Los presets tienen crecimiento real 0%.

| Control | Cálculo manual esperado | Resultado comprobado |
| --- | --- | --- |
| TC NIC 29, Argentina en Atraso AR/VE | Cierre = 1.120 × 1,16 = **1.299,20**. Presupuesto oficial = 1.120 × 1,24 = **1.388,80**. Paralelo del escenario = 1.299,20 × 1,18 = **1.533,056**. | Tablero e Inspector usan 1.299 y 1.533 al redondear a pesos. La matriz identifica el TC elegido. |
| TC NIC 21, Chile en Deval. Andina/MX | Proxy de promedio = (960 + 960 × 1,14) ÷ 2 = **1.027,20**. Promedio Budget = **974,40**. | Tablero muestra **1.027** y cierre **1.094**. El CSV local coincide con la traducción aplicando 974,40 ÷ 1.027,20 a la exposición local. |
| USD 1:1, Ecuador en Estrés Regional | Inicial, promedio y cierre **1**. Una devaluación de 17% no mueve estos supuestos. | EC y PA mantuvieron TC **1,00**, devaluación **0%** y el mismo CSV ante el intento forzado. El control normal está deshabilitado. |
| Inflación en USD | (1 + inflación) × TC inicial / TC de reporte − 1. Para AR Atraso Oficial, **27,5862%**. Para CL Deval. Andina/MX, **−1,6822%**. Para EC Estrés, **4,2%**. | Tablero local **+27,6% / −1,7% / +4,2%**. El sitio publicado mostraba **−7,7%** para CL al usar devaluación de cierre como denominador. |
| Precio local y pass-through | Factor de precio = (1 + inflación × traslado) escenario ÷ el mismo factor del Budget. AR Atraso, 1,336 ÷ 1,256 = **1,063694**. EC Estrés, 1,0315 ÷ 1,0187 = **1,012565**. | En CSV local, ventas totales **14.798,089** y **7.584,814**, respectivamente, luego de aplicar FX y ponderar exposición. |
| Ventas y volumen | Ventas AR Atraso = 12.325 + 2.175 × 1,063694… × 1.388,80 ÷ 1.299,20. En Base AR, crecimiento +10% multiplica ventas y COGS por 1,10. | AR Atraso **14.798,089**. AR Base con volumen +10% **15.950** en ventas y **−8.294** en COGS, OPEX **−3.987,500**. |
| COGS y OPEX | COGS Budget = ventas × (1 − margen bruto). OPEX Budget = ventas × tasa OPEX. Aplicar al tramo local el índice IPC relativo, TC Budget/escenario y factor salarial. Argentina Atraso tiene salario +3,5%, que aporta un multiplicador **1,0175** a COGS local y **1,0245** a OPEX local. | AR Atraso **−8.781,338** y **−4.759,943**. Tramos en USD sin exposición al FX y OPEX fijo ante volumen aislado. |
| Margen bruto, EBITDA y ajuste | Ingresos + COGS con signo = margen bruto. EBITDA = margen bruto + OPEX con signo + ajuste manual. Los márgenes dividen por ingresos. | AR Atraso **6.016,752** y **1.256,809**. AR Base con ajuste −10.000 lleva Δ EBITDA a **−10.000**. Sin ingresos, los márgenes se muestran como n/d. |
| D&A y EBIT | D&A Budget = ventas × tasa de D&A. D&A local se convierte al TC de reporte y en AR/VE ajusta por IPC relativo como aproximación. EBIT = EBITDA − D&A. | AR Atraso D&A **−695,152** y EBIT **561,657**. CL Deval. Andina/MX, D&A **−443,944**. EC Estrés, **−255,000**. |
| RECPAM estimado | −posición monetaria media local × IPC / TC cierre. AR Atraso: −(14.500 × 8% × 1.388,80) × 48% ÷ 1.299,20 = **−595,200**. AR Base con pasivo neto −8%: **+371,200**. VE con macro Base y Paralelo: −6.000 × 10% × 48% ÷ 1,15 = **−250,435**. | Los tres valores coinciden en CSV local. En Atraso AR/VE el publicado mostraba **−139** para AR por el factor fijo de 0,25. El publicado mantenía **−72** para VE bajo ambos tipos de cambio. |
| Resultado financiero y EBT | Resultado financiero base en USD = ventas Budget × tasa demo. Se suma RECPAM, luego EBIT. CL, por ejemplo, 13.000 × −0,9% = **−117** y EBT **1.985,891**. | CSV local **−117,000 / 1.985,891**. |
| Impuesto y resultado neto | Impuesto = −alícuota × máximo(EBT, 0) por país. CL, −1.985,891004… × 27% = **−536,191**. Neto = EBT + impuesto. AR Atraso, EBT negativo e impuesto 0. | CL impuesto **−536,191**, neto **1.449,700**. AR impuesto **0** y neto **−352,543**. También se verificó guardar alícuota 0%. |
| Δ moneda y margen | Escenario − Budget oficial por partida. Participaciones de los países se suman por importe. Margen regional = resultado pertinente ÷ ingresos regionales. Δ de margen = escenario − Budget en pp. | Budget oficial **0** en todos los Δ. La vista móvil muestra Δ de la entidad elegida. USD y moneda local comparten Δ en USD. |
| Puente de EBITDA | EBITDA Base + suma de los Δ de EBITDA por país − EBITDA simulado = **0**. | **0** en los cuatro presets con los dos criterios cambiarios. |

## P&L por régimen en el sitio publicado

Los tres casos reproducen la lógica original y su CSV en miles de USD enteros. Cada par muestra cálculo manual en Python / CSV publicado. La prueba aritmética identifica qué fórmula ejecutó el sitio. Los resultados con las fórmulas corregidas figuran en la sección siguiente.

| Línea | AR Atraso oficial | CL Deval. Andina/MX | EC Estrés USD 1:1 |
| --- | ---: | ---: | ---: |
| Ingresos | 14.781,273 / 14.781 | 12.228,612 / 12.229 | 7.589,148 / 7.589 |
| Costo de Ventas | -8.761,690 / -8.762 | -6.574,622 / -6.575 | -4.290,953 / -4.291 |
| Margen Bruto | 6.019,583 / 6.020 | 5.653,989 / 5.654 | 3.298,195 / 3.298 |
| OPEX | -4.743,456 / -4.743 | -2.963,405 / -2.963 | -1.848,713 / -1.849 |
| Adj. Manual | 0,000 / 0 | 0,000 / 0 | 0,000 / 0 |
| EBITDA | 1.276,127 / 1.276 | 2.690,585 / 2.691 | 1.449,482 / 1.449 |
| D&A | -637,576 / -638 | -468,000 / -468 | -255,000 / -255 |
| EBIT | 638,551 / 639 | 2.222,585 / 2.223 | 1.194,482 / 1.194 |
| Resultado Financiero / RECPAM | -440,800 / -441 | -138,450 / -138 | -60,000 / -60 |
| EBT | 197,751 / 198 | 2.084,135 / 2.084 | 1.134,482 / 1.134 |
| Impuesto a las Ganancias estimado | -69,213 / -69 | -562,716 / -563 | -283,620 / -284 |
| Resultado Neto | 128,538 / 129 | 1.521,418 / 1.521 | 850,861 / 851 |
| RECPAM por separado en Inspector | -139,200 / -139 | 0,000 / sin línea separada | 0,000 / sin línea separada |

## P&L por régimen corregido

AR usa Atraso AR/VE oficial. CL usa Deval. Andina/MX oficial. EC usa Estrés Regional oficial. VE conserva los supuestos macro Base y usa CCL/Paralelo.

| Línea | AR oficial | CL promedio | EC USD 1:1 | VE paralelo |
| --- | ---: | ---: | ---: | ---: |
| Ingresos | 14.798,089 / 14.798,089 | 12.470,632 / 12.470,632 | 7.584,814 / 7.584,814 | 5.334,783 / 5.334,783 |
| Costo de Ventas | -8.781,337 / -8.781,337 | -6.830,175 / -6.830,175 | -4.291,447 / -4.291,447 | -3.330,783 / -3.330,783 |
| Margen Bruto | 6.016,752 / 6.016,752 | 5.640,457 / 5.640,457 | 3.293,367 / 3.293,367 | 2.004,000 / 2.004,000 |
| OPEX | -4.759,943 / -4.759,943 | -3.093,622 / -3.093,622 | -1.849,045 / -1.849,045 | -1.424,087 / -1.424,087 |
| Adj. Manual | 0,000 / 0,000 | 0,000 / 0,000 | 0,000 / 0,000 | 0,000 / 0,000 |
| EBITDA | 1.256,809 / 1.256,809 | 2.546,835 / 2.546,835 | 1.444,322 / 1.444,322 | 579,913 / 579,913 |
| D&A | -695,152 / -695,152 | -443,944 / -443,944 | -255,000 / -255,000 | -234,783 / -234,783 |
| EBIT | 561,657 / 561,657 | 2.102,891 / 2.102,891 | 1.189,322 / 1.189,322 | 345,130 / 345,130 |
| Resultado Financiero / RECPAM | -914,200 / -914,200 | -117,000 / -117,000 | -60,000 / -60,000 | -430,435 / -430,435 |
| Resultado financiero base | -319,000 / -319,000 | -117,000 / -117,000 | -60,000 / -60,000 | -180,000 / -180,000 |
| RECPAM estimado | -595,200 / -595,200 | 0,000 / 0,000 | 0,000 / 0,000 | -250,435 / -250,435 |
| EBT | -352,543 / -352,543 | 1.985,891 / 1.985,891 | 1.129,322 / 1.129,322 | -85,304 / -85,304 |
| Impuesto a las Ganancias estimado | 0,000 / 0,000 | -536,191 / -536,191 | -282,330 / -282,330 | 0,000 / 0,000 |
| Resultado Neto | -352,543 / -352,543 | 1.449,700 / 1.449,700 | 846,991 / 846,991 | -85,304 / -85,304 |

## P&L consolidado en Presupuesto Base oficial

| Línea | Publicado, manual / CSV entero | Local, manual / CSV |
| --- | ---: | ---: |
| Ingresos | 89.700,000 / 89.700 | 92.000,000 / 92.000,000 |
| Costo de Ventas | -49.487,500 / -49.487 | -49.487,500 / -49.487,500 |
| Margen Bruto | 40.212,500 / 40.213 | 42.512,500 / 42.512,500 |
| OPEX | -20.662,500 / -20.662 | -22.962,500 / -22.962,500 |
| Adj. Manual | 0,000 / 0 | 0,000 / 0,000 |
| EBITDA | 19.550,000 / 19.550 | 19.550,000 / 19.550,000 |
| D&A | -3.424,500 / -3.424 | -3.424,500 / -3.424,500 |
| EBIT | 16.125,500 / 16.125 | 16.125,500 / 16.125,500 |
| Resultado Financiero / RECPAM | -1.296,300 / -1.296 | -1.790,700 / -1.790,700 |
| Resultado financiero base | Sin línea propia | -1.131,500 / -1.131,500 |
| RECPAM estimado | Sin línea propia | -659,200 / -659,200 |
| EBT | 14.829,200 / 14.829 | 14.334,800 / 14.334,800 |
| Impuesto a las Ganancias estimado | -4.441,585 / -4.442 | -4.270,705 / -4.270,705 |
| Resultado Neto | 10.387,615 / 10.388 | 10.064,095 / 10.064,095 |

## Lectura de las comparaciones

- Publicado, **920 comparaciones** del P&L y RECPAM contra las fórmulas originales, con diferencia máxima de **0,5 USD miles** atribuible al formato en enteros. La reproducción aritmética del modelo publicado permite localizar sus supuestos débiles.
- Local, **1.136 comparaciones** en ocho combinaciones de cuatro presets y dos criterios de cambio. Error máximo del CSV de aproximadamente **0,000000001 USD miles**. El subconjunto con filtros, shocks, pérdida fiscal, volumen, RECPAM pasivo y validaciones se verifica en la captura de interacción.
- La verificación integral recalcó **1.600 celdas**, **320 encabezados de sensibilidad**, **1.280 comparaciones de moneda, márgenes, Δ y centros**, y **1.904 importes** de P&L con subconjuntos de países por motor de navegador.
- El P&L Base tiene utilidad. La conciliación a cero se refiere al **desvío frente al Budget** y al residuo del puente de EBITDA.
- Reproducción y evidencia en [Informe de auditoría](AUDITORIA-FINANCIERA.md) y en los scripts de la carpeta `tests/`.
