# Correspondencia entre la tesis, los scripts y los datos

Numeración de tablas, figuras y epígrafes según la versión v23 de la tesis (release `v1.5-deposito`). Respecto de `v1.3-deposito`, las Tablas 9 a 12 se renumeraron en orden de aparición: las antiguas 10, 11, 12 y 9 son ahora 9, 10, 11 y 12.

Para cada resultado cuantitativo de la tesis se indica:
- el epígrafe o la tabla donde aparece;
- el script de `gee/` que lo genera;
- el archivo de datos donde queda registrado.

| Tesis (epígrafe / tabla) | Resultado | Script | Archivo de datos |
|---|---|---|---|
| 4.3.4.1, 5.2.3.1 | Diseño, entrenamiento y métricas del Random Forest (R² = 0,77; RMSE = 13,2 tC/ha) | `rf_biomass_mdb_to_sinu.js`, `rf_biomass_mdb_to_madrededios.js` | `datos/resultados_gee/random_forest_metricas.csv` |
| Tabla 4 | Notación, unidades y estatus empírico de las variables | — | `datos/tablas_tesis/tabla_4.csv` |
| Tabla 6 | Correspondencia entre observación de la Tierra, variables biofísicas y conceptos SEEA-EA | — | `datos/tablas_tesis/tabla_6.csv` |
| 5.2.4, Tabla 7 | Indicadores de vegetación y perturbación del Sinú 2020–2024 (la superficie RADD procede de `radd_hansen_recalculo.js`) | `validation_sinu.js`, `sinu_change_2020_2024.js` | `datos/resultados_gee/sinu_indicadores.csv`, `datos/tablas_tesis/tabla_7.csv` |
| 5.2.4, Tabla 8 | Escenarios de exposición del stock de carbono del Sinú | `rf_biomass_mdb_to_sinu.js` (densidad) | `datos/tablas_tesis/tabla_8.csv` |
| 5.2.4 (benchmark), Figura 2; 5.2.6, Tabla 12 (comparación cualitativa) | Benchmark de Murray–Darling y comparación con cuentas oficiales | `validation_murray.js` | `datos/resultados_gee/murray_darling_indicadores.csv`, `benchmark_murray_darling.csv`, `datos/tablas_tesis/tabla_12.csv` |
| 5.2.4.3, Tabla 9 | Indicadores del Alto Madre de Dios (la superficie RADD no se considera fiable) | `validation_madre_de_dios.js` | `datos/resultados_gee/madre_de_dios_indicadores.csv`, `datos/tablas_tesis/tabla_9.csv` |
| 5.2.4.5 | Contraste con el IFN del IDEAM (142,0 tCO₂/ha) y con Asner et al. (2010) (336,8 tCO₂/ha) | — (fuentes externas) | `datos/fuentes_datos.csv` |
| 5.2.4.6, Tabla 10 | Comparación con ESA CCI y GEDI L4B; configuraciones A, B y C; densidad en píxeles perdidos | `validation_tropical_ind.js` | `datos/resultados_gee/comparacion_productos_referencia.csv`, `densidad_pixeles_perdidos.csv`, `datos/tablas_tesis/tabla_10.csv` |
| 5.2.4.7, Tabla 11 | Validación cruzada aleatoria y por bloques; sensibilidad a la etiqueta ESA CCI 2020 | `validation_blocks_label2020.js` | `datos/resultados_gee/validacion_cruzada_bloques.csv`, `sensibilidad_etiqueta_2020.csv`, `datos/tablas_tesis/tabla_11.csv` |
| 5.2.6.3, Tabla 13 | Comparación descriptiva con implementaciones nacionales | — | `datos/tablas_tesis/tabla_13.csv` |
| Anexo I, Tabla A.1 | Cuentas SEEA-AI paralelas del Sinú y del Alto Madre de Dios | `validation_sinu.js`, `validation_madre_de_dios.js`, scripts RF | `datos/tablas_tesis/tabla_A_1.csv` |
| Anexo I, Tabla A.2 | Sensibilidad de la exposición en el Alto Madre de Dios (446–737 M USD) | `rf_biomass_mdb_to_madrededios.js` | `datos/tablas_tesis/tabla_A_2.csv` |
| Figura 2 (5.2.4) | Condición en Murray–Darling 2018-19 | `validation_murray.js` | `results/panel_murray_s2_condition.jpg` |
| Figuras 3, 4 y 5 (5.2.4) | Sinú: condición, perturbaciones Hansen/RADD y biomasa con su variación | `validation_sinu.js`, `rf_biomass_mdb_to_sinu.js` | `results/panel_sinu_*.jpg` |
| Figuras 6 y 7 (5.2.4.3) y A.1 (Anexo I) | Alto Madre de Dios: condición, perturbaciones y biomasa | `validation_madre_de_dios.js`, `rf_biomass_mdb_to_madrededios.js` | `results/panel_madrededios_*.jpg` |
| Figura 8 (5.2.4.6) | Sesgo y R² frente a ESA CCI y GEDI por configuración | `calculos/figuras_tesis.py` | `results/fig8_comparacion_referencias.png` (a partir de `comparacion_productos_referencia.csv`) |
| 5.2.4, 5.2.4.3, 5.2.7, 6.2.2; Tablas 7, 9 y A.1 | Superficies a resolución nativa: RADD con la última versión de la colección a 10 m, Hansen en su malla e intersección Hansen∩RADD | `radd_hansen_recalculo.js` | `datos/resultados_gee/recalculo_radd_hansen_subcuencas.csv` |
| 5.2.4.3; Tablas 9 y A.1 | Pérdida con firma minera probable y área quemada del Alto Madre de Dios en malla nativa | `firma_minera_recalculo.js` | `datos/resultados_gee/madre_de_dios_indicadores.csv` |
| Figura 9 (5.2.4.7) | Exposiciones alternativas frente a los rangos de escenarios | `calculos/figuras_tesis.py` | `results/fig9_exposicion_contrastes.png` (a partir de `densidad_pixeles_perdidos.csv` y `sensibilidad_etiqueta_2020.csv`) |

| Todas las cifras derivadas (Tablas 8 y A.2, 5.2.4.5, 5.2.4.6, 5.2.4.7, 5.2.5.5, conversiones) | Recalculadas y comprobadas: 79/79 | `calculos/verificar_cifras_tesis.py` | `calculos/verificacion_cifras.csv` |
| 5.2.5.5 Lectura económica: reducción bruta anual del componente de carbono del activo forestal frente al PIB, repartida en las cinco capas anuales de pérdida 2020–2024 (Sinú 0,12 % del PIB de Córdoba; Alto Madre de Dios ≈13 % del PIB de Madre de Dios; banda por densidad y precio 0,08–0,35 % y 8,5–18 %; 0,23 % y 12 % con la densidad de los píxeles perdidos; la fracción de liberación λ_R fecha la emisión y no acota la reducción) | Comprobaciones D1–D30 con el PIB oficial (DANE, BCRP), los tipos de cambio medios y la tarifa del impuesto colombiano al carbono (DIAN, 2024) | `calculos/verificar_cifras_tesis.py`, `datos/fuentes_datos.csv` | `calculos/verificacion_cifras.csv` |

## Configuraciones del módulo de biomasa
- **A (transferencia pura):** entrenado solo con muestras de Murray–Darling.
- **B (la de la tesis):** muestras de Murray–Darling y muestras de la propia cuenca tropical. Corresponde a `ADD_SINU_TRAINING = true` y `ADD_MDD_TRAINING = true`.
- **C (cuenca retenida):** muestras de Murray–Darling y de la *otra* cuenca tropical, de modo que la cuenca evaluada no se ve en el entrenamiento.

## Lo que no está en este repositorio
- **Datos de parcelas de campo.** Se solicitaron al IDEAM (Inventario Forestal Nacional, coordenadas reales) y a la red RAINFOR sin obtener acceso. La validación de campo queda como línea futura (epígrafes 5.2.4.7 y 8.2).
- **Imágenes de satélite de origen.** Se leen directamente de los catálogos de Earth Engine (`datos/fuentes_datos.csv`).
