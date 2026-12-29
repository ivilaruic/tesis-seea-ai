# Resultados de las ejecuciones de Earth Engine (registro verificable)

Este archivo recoge las salidas de consola de los scripts de `gee/` que sustentan las cifras empíricas de la tesis. Las mismas cifras están en formato CSV en `datos/resultados_gee/`, y su correspondencia con cada epígrafe y tabla de la tesis se detalla en `docs/correspondencia_tesis.md`.

**Metadatos de reproducibilidad.** Las ejecuciones se hicieron en el Code Editor de Google Earth Engine (consola interactiva). Las ejecuciones originales de los indicadores y del Random Forest no conservan la fecha ni el commit que las produjo (epígrafe 4.5 de la tesis). Las validaciones de los epígrafes 5.2.4.6 y 5.2.4.7 se ejecutaron el 21/11/2026 (`docs/reproducibilidad.md`). Para reejecutar, conviene anotar la fecha y el hash del commit (`git rev-parse --short HEAD`).

## Murray–Darling — `validation_murray.js` (área: `projects/seea-ai/assets/mdb_boundary`)
| Variable | Valor | Unidad | Escala | Ventana temporal | Fuente |
|---|---|---|---|---|---|
| Superficie de la cuenca | 1.059.394 | km² | — | — | MDBA, Water Act 2007 |
| Escenas Sentinel-2 | 3.354 | número | — | 2018-12-01 / 2019-02-28 | S2_SR_HARMONIZED |
| NDVI medio | 0,229 | – | 500 m | verano 2018-19 | Sentinel-2 |
| Indicador de condición C (verdor) | 0,274 | 0–1 | 500 m | verano 2018-19 | Sentinel-2 (referencia H = 0,70) |
| NDVI Landsat | 0,277 | – | 500 m | verano 2018-19 | Landsat 8 (diferencia S2 − Landsat = −0,048) |
| Carbono de la biomasa aérea | 48,0 | tCO₂/ha | 300 m | línea base 2010 | NASA/ORNL |
| Producción primaria neta | 12,6 | tCO₂/ha·año | 500 m | 2018 | MODIS MOD17A3HGF |
| Proxy de pérdida de suelo (RUSLE) | 0,63 | t/ha·año | 300 m | año fiscal 2018-19 | CHIRPS + SRTM + NDVI |
| Pérdida de cubierta arbórea Hansen | 524.266 | ha | 300 m | 2018-19 | UMD Hansen GFC v1.12 |
| Área quemada MODIS | 193.105 | ha | 500 m | año fiscal 2018-19 | MCD64A1 |

## Random Forest — `rf_biomass_mdb_to_sinu.js` (etiqueta: NASA/ORNL `agb`, 2010, 300 m)
| Variable | Valor | Unidad | Notas |
|---|---|---|---|
| n de entrenamiento / prueba | 5.035 / 829 | número | partición aleatoria 70/30 por píxel en Murray–Darling |
| Predictores | 12 | – | B2–B12, NDVI, NDWI, NBR, elevación, pendiente, precipitación |
| R² (prueba, Murray–Darling) | 0,77 | – | conjunto de prueba reservado; por bloques de 1°, R² = 0,76 (epígrafe 5.2.4.7) |
| RMSE | 13,2 | tC/ha | ≈ 48,4 tCO₂/ha |
| Media en Murray–Darling (RF) | 14,6 | tC/ha | = 53,5 tCO₂/ha (etiqueta NASA/ORNL: 13,1 tC/ha) |
| Sinú 2020 / 2024 (configuración B) | 132,3 / 139,7 | tCO₂/ha | `ADD_SINU_TRAINING = true` |
| ΔAGB Sinú | +8,9 | tCO₂/ha | cambio relativo, calculado con valores sin redondear |

## Río Sinú — `validation_sinu.js` (área: HydroBASINS `MAIN_BAS`, cuenca completa)
| Variable | Valor | Unidad | Escala | Ventana temporal | Fuente |
|---|---|---|---|---|---|
| Superficie de la cuenca | 14.065 | km² | — | — | HydroSHEDS `hybas_7`, `MAIN_BAS` |
| NDVI 2020 / 2024 | 0,563 / 0,622 | – | 300 m | ventanas dic–mar 2019-20 / 2023-24 | Sentinel-2 |
| Indicador de condición C (verdor) 2020 / 2024 | 0,642 / 0,714 | 0–1 | 300 m | ventanas dic–mar | Sentinel-2 (referencia H = 0,85) |
| NDVI Landsat 2024 | 0,655 | – | 500 m | dic 2023–mar 2024 | Landsat 8 (diferencia = −0,033) |
| Producción primaria neta 2020 / 2023 | 23,2 / 20,8 | tCO₂/ha·año | 500 m | anual | MODIS MOD17A3HGF |
| Proxy de pérdida de suelo | 0,45 | t/ha·año | 1000 m | 2023-24 | CHIRPS + SRTM + NDVI |
| Pérdida de cubierta arbórea Hansen | 14.580 | ha | 30 m | 2020-2024 | UMD Hansen GFC v1.12 |
| Alertas RADD confirmadas (Alert = 3) | 5.763 | ha | 10 m | 2020-2024 | WUR RADD (Sentinel-1), versión `sa_20261212`; `radd_hansen_recalculo.js` |
| Intersección Hansen ∩ RADD | 1.686 | ha | 10 m | 2020-2024 | `radd_hansen_recalculo.js` |
| Área quemada MODIS | 3.246 | ha | 500 m | 2020-2024 | MCD64A1 |

> **Nota sobre las superficies de perturbación (v1.5).** Las superficies de pérdida Hansen y de alertas RADD del Alto Madre de Dios se recalcularon en diciembre de 2026 con `gee/radd_hansen_recalculo.js`: cada producto en su malla nativa, RADD con la versión más reciente de la colección (`first()`, versión `sa_20261212`) e intersección espacial. La suma a 100 m de `validation_madre_de_dios.js` sobrestimaba ambas superficies: Hansen, 57.141 ha frente a 42.617 ha en malla nativa (+34 %); RADD, 148.930 ha frente a 41.814 ha. En el Sinú, sumado a 30 m, la pérdida Hansen apenas cambia (14.580 ha frente a 14.604 ha) y la superficie RADD pasa de 5.605 a 5.763 ha. La composición con `sort('system:time_end', false).mosaic()` no era la causa del exceso: a igual escala da menos superficie (19.775 ha en el Alto Madre de Dios y 3.599 ha en el Sinú). Los resultados por subcuenca están en `datos/resultados_gee/recalculo_radd_hansen_subcuencas.csv`.

## Lectura económica (Sinú) — epígrafe 5.2.4 y Tabla 8 de la tesis
En la cuenca hay un aumento neto de verdor (ΔNDVI +0,058, calculado con valores sin redondear; ΔC +0,072, es decir, +11,2 %; ΔAGB +8,9 tCO₂/ha) que convive con pérdidas localizadas de cubierta arbórea. La exposición bruta del stock de carbono en los píxeles con pérdida de cubierta arbórea es **puntual**:

14.580 ha × ≈130 tCO₂/ha ≈ 1,90 MtCO₂ → a 25 USD/tCO₂, ≈ **47,4 millones de USD**.

- Sensibilidad a la densidad y al precio: de 32,1 a 65,6 millones.
- La fracción de liberación λ_R no acota la reducción del stock; fecha la emisión. Con λ_R = 0,30 y 0,60, la parte emitida de inmediato sería de 14,2 y 28,4 millones.
- Repartida en cinco años, la reducción bruta anual equivale al 0,12 % del PIB de Córdoba (0,08–0,35 % según la densidad y el precio; 0,23 % con la densidad de los píxeles perdidos; epígrafe 5.2.5.5).

Al no ser un flujo anual, la cifra no se capitaliza. Con la densidad de los píxeles efectivamente perdidos, la exposición sería de 64,6 a 111,6 millones (epígrafe 5.2.4.6), por lo que el escenario base es conservador.

---

## Alto Madre de Dios — `validation_madre_de_dios.js` (área: HydroBASINS `hybas_8`, prefijo Pfafstetter)
| Variable | Valor | Unidad | Escala | Ventana temporal | Fuente |
|---|---|---|---|---|---|
| Superficie de la cuenca | 35.183,22 | km² | — | — | HydroSHEDS `hybas_8`, prefijo de `PFAF_ID` (PREFIX_LEN = 7) |
| Pérdida de cubierta arbórea Hansen | 42.617 | ha | malla nativa (~30 m) | 2020-2024 | UMD Hansen GFC v1.12; `radd_hansen_recalculo.js` |
| Alertas RADD confirmadas (Alert = 3) | 41.814 | ha | 10 m | 2020-2024 | WUR RADD (Sentinel-1), versión `sa_20261212`; `radd_hansen_recalculo.js` |
| Intersección Hansen ∩ RADD | 23.926 | ha | 10 m | 2020-2024 | `radd_hansen_recalculo.js` (56 % de la pérdida Hansen) |
| NDVI 2020 / 2024 | 0,773 / 0,792 | – | 300 m | estación seca jun.-sep. 2020 / 2023 | Sentinel-2 |
| Indicador de condición C (verdor) 2020 / 2024 | 0,904 / 0,926 | 0–1 | 300 m | jun–sep 2020 / 2023 | Sentinel-2 (referencia H = 0,85) |
| NDVI Landsat 2024 | 0,813 | – | 500 m | jun–sep 2023 | Landsat 8 (diferencia S2 − Landsat = −0,021) |
| Producción primaria neta 2020 / 2023 | 48,8 / 49,6 | tCO₂/ha·año | 500 m | anual | MODIS MOD17A3HGF |
| Proxy de pérdida de suelo | 0,32 | t/ha·año | 1000 m | 2022-23 | CHIRPS + SRTM + NDVI |
| Área quemada MODIS | 2.757 | ha | 500 m | 2020-2024 | MCD64A1 |
| Pérdida con firma minera (máscara SWIR/NDVI) | 1.964 | ha | malla nativa (~30 m) | 2020-2024 | Hansen ∩ SWIR alto / NDVI bajo |

> **Nota sobre la delimitación.** El Sinú es una cuenca costera independiente y se selecciona bien con `MAIN_BAS` de HydroBASINS. El Alto Madre de Dios, en cambio, es un afluente amazónico, y `MAIN_BAS` arrastra toda la red amazónica aguas arriba (unos 5,9 millones de km² en la primera ejecución). Por eso se delimita por coincidencia de prefijo del código Pfafstetter (`PFAF_ID`) en el nivel más fino `hybas_8`. El ajuste de `PREFIX_LEN` está documentado en los comentarios `FIX` de los scripts: con 6 dígitos salen 125.554 km² y con 7, 35.183 km², que es el valor adoptado.

> La pérdida con firma minera (1.964 ha) es una fracción pequeña de la pérdida Hansen total (42.617 ha) y probablemente infraestima la superficie minera (el filtro espectral, B11 > 0,25 y NDVI < 0,3, omite pozas inundadas, zonas revegetadas y la pérdida de 2024), aunque no es una cota inferior estricta: puede incluir falsos positivos, como barras fluviales, deslizamientos o suelo desnudo. El resto de la pérdida no puede atribuirse a una causa concreta sin un análisis de impulsores.

## Random Forest — `rf_biomass_mdb_to_madrededios.js` (etiqueta: NASA/ORNL `agb`, 2010, 300 m)
| Variable | Valor | Unidad | Notas |
|---|---|---|---|
| n de entrenamiento / prueba | 5.225 / 829 | número | partición 70/30 en Murray–Darling más muestras tropicales del Alto Madre de Dios en el entrenamiento (`ADD_MDD_TRAINING = true`) |
| Predictores | 12 | – | receta idéntica |
| R² (prueba, Murray–Darling) | 0,77 | – | sin cambios respecto de la configuración del Sinú |
| RMSE | 13,3 | tC/ha | ≈ 48,8 tCO₂/ha |
| Alto Madre de Dios 2020 / 2024 | 409,8 / 414,0 | tCO₂/ha | `ADD_MDD_TRAINING = true` |
| ΔAGB Alto Madre de Dios | +4,3 | tCO₂/ha | media de cuenca, calculada con valores sin redondear |

> **Contraste de la densidad (epígrafes 5.2.4.5 y 5.2.4.6).**
> - Frente a la media regional de Asner et al. (2010), de 336,8 tCO₂/ha, la densidad estimada queda un 21,7 % por encima.
> - Frente a ESA CCI 2020 y GEDI L4B queda entre un 3 % y un 12 % por debajo.
> - El escenario del Alto Madre de Dios se sitúa, por tanto, en la parte alta del rango plausible.

## Lectura económica (Alto Madre de Dios) — epígrafe 5.2.4.3 y Anexo I (Tabla A.2) de la tesis
La exposición del stock de carbono asociada a la pérdida de cubierta arbórea es localizada:

42.617 ha × ≈410 tCO₂/ha ≈ 17,5 MtCO₂ → a 25 USD/tCO₂, ≈ **436,8 millones de USD**.

- Sensibilidad a la densidad (390–430 tCO₂/ha) y al precio (20–30 USD/tCO₂): de 332 a 550 millones.
- La fracción de liberación λ_R no acota la reducción del stock; fecha la emisión. Con λ_R = 0,30 y 0,60, la parte emitida de inmediato sería de 131,0 y 262,1 millones.
- Repartida en cinco años, la reducción bruta anual equivale a cerca del 9,7 % del PIB de Madre de Dios (6,4–13 % según la densidad y el precio; 9 % con la densidad de los píxeles perdidos; epígrafe 5.2.5.5).

La cifra es un orden de magnitud superior a la del Sinú porque la superficie perdida es unas 2,9 veces mayor y la densidad de carbono, unas 3,2 veces más alta. Como en el Sinú, es una exposición puntual del stock y no un flujo anual, de modo que no se capitaliza.

> La producción primaria neta no equivale al secuestro neto. La densidad de biomasa es una aproximación relativa anclada en la línea base NASA/ORNL de 2010, no un inventario anual absoluto. La sensibilidad a una etiqueta de 2020 se cuantifica en el epígrafe 5.2.4.7 (`datos/resultados_gee/sensibilidad_etiqueta_2020.csv`).
