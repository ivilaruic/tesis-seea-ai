"""
Recalcula todas las cifras derivadas de la tesis a partir de sus insumos y las compara
con los valores publicados en el texto. Si alguna no coincide (tolerancia de redondeo),
el script termina con error.

Uso:  python calculos/verificar_cifras_tesis.py
Salida: calculos/verificacion_cifras.csv
"""
import csv, os, sys

C2CO2 = 44 / 12          # carbono -> CO2
CF = 0.47                # fracción de carbono de la biomasa (IPCC, 2006)
P_BASE, P_MIN, P_MAX = 25, 20, 30   # USD/tCO2 (World Bank, 2024)
A_SINU, A_MDD = 14_580, 42_617       # ha de pérdida Hansen 2020-2024 (Sinú: suma a 30 m; AMdD: malla nativa, v1.5)
A_MDD_100M = 57_141                  # AMdD, suma a 100 m usada hasta v1.4 (sobrestimada; sustituida)
R_SINU, R_MDD = 5_763, 41_814        # ha de alertas RADD confirmadas 2020-2024, última versión, malla de 10 m
I_SINU, I_MDD = 1_686, 23_926        # ha de intersección Hansen ∩ RADD

def expo(area_ha, dens_tco2, precio, lam=1.0):
    """Exposición bruta del stock de carbono, millones de USD (epígrafe 4.3.6.7)."""
    return area_ha * dens_tco2 * precio * lam / 1e6

filas = []
def chk(id_, descripcion, calculado, publicado, tol, ubicacion):
    ok = abs(calculado - publicado) <= tol
    filas.append(dict(id=id_, descripcion=descripcion, calculado=round(calculado, 3),
                      publicado=publicado, tolerancia=tol, coincide=ok, ubicacion_tesis=ubicacion))

# --- Sinú (Tabla 8) ---
chk('S1', 'Sinú, escenario conservador (110 tCO2/ha, 20 USD)', expo(A_SINU, 110, P_MIN), 32.1, 0.05, 'Tabla 8')
chk('S2', 'Sinú, escenario base (130 tCO2/ha, 25 USD)', expo(A_SINU, 130, P_BASE), 47.4, 0.05, 'Tabla 8')
chk('S3', 'Sinú, escenario alto (150 tCO2/ha, 30 USD)', expo(A_SINU, 150, P_MAX), 65.6, 0.05, 'Tabla 8')
chk('S4', 'Sinú, base con lambda_R = 0,30', expo(A_SINU, 130, P_BASE, 0.30), 14.2, 0.1, 'Resumen; 5.2.4')
chk('S5', 'Sinú, stock expuesto (MtCO2)', A_SINU * 130 / 1e6, 1.90, 0.01, 'results/VALIDATION_RESULTS.md; 5.2.4')
# --- Alto Madre de Dios (Tabla A.2) ---
chk('M1', 'AMdD, escenario conservador (390, 20 USD)', expo(A_MDD, 390, P_MIN), 332.4, 0.05, 'Tabla A.2')
chk('M2', 'AMdD, escenario base (410, 25 USD)', expo(A_MDD, 410, P_BASE), 436.8, 0.05, 'Tabla A.2; 5.2.4.3')
chk('M3', 'AMdD, escenario alto (430, 30 USD)', expo(A_MDD, 430, P_MAX), 549.8, 0.05, 'Tabla A.2')
chk('M4', 'AMdD, base con lambda_R = 0,30', expo(A_MDD, 410, P_BASE, 0.30), 131.0, 0.05, 'Anexo I')
chk('M5', 'AMdD, base con lambda_R = 0,60', expo(A_MDD, 410, P_BASE, 0.60), 262.1, 0.05, 'Anexo I')
chk('M6', 'AMdD, stock expuesto (MtCO2)', A_MDD * 410 / 1e6, 17.5, 0.05, 'Anexo I')
# --- Contraste con IDEAM (epígrafe 5.2.4.5) ---
ideam_c, ideam_se = 38.74, 4.58        # MgC/ha, bosque región Caribe (IFN)
ideam = ideam_c * C2CO2
chk('I1', 'IDEAM: densidad oficial (tCO2/ha)', ideam, 142.0, 0.05, '5.2.4.5')
chk('I2', 'IDEAM: límite inferior IC95 (tCO2/ha)', (ideam_c - 1.96 * ideam_se) * C2CO2, 109.1, 0.1, '5.2.4.5')
chk('I3', 'IDEAM: límite superior IC95 (tCO2/ha)', (ideam_c + 1.96 * ideam_se) * C2CO2, 175.0, 0.1, '5.2.4.5')
chk('I4', 'Desviación RF (132) frente a IDEAM (%)', (132 / ideam - 1) * 100, -7.1, 0.05, '5.2.4.5')
chk('I5', 'Exposición con densidad IDEAM (M USD)', expo(A_SINU, ideam, P_BASE), 51.8, 0.05, '5.2.4.5')
chk('I6', 'Exposición IDEAM, IC inferior', expo(A_SINU, (ideam_c - 1.96 * ideam_se) * C2CO2, P_BASE), 39.8, 0.1, '5.2.4.5')
chk('I7', 'Exposición IDEAM, IC superior', expo(A_SINU, (ideam_c + 1.96 * ideam_se) * C2CO2, P_BASE), 63.8, 0.1, '5.2.4.5')
# --- Contraste con Asner et al. (2010) ---
asner_c = 395e6 / 4.3e6                # 395 Tg C / 4,3 Mha
chk('A1', 'Asner: densidad media (MgC/ha)', asner_c, 91.9, 0.05, '5.2.4.5')
chk('A2', 'Asner: densidad media (tCO2/ha)', asner_c * C2CO2, 336.8, 0.05, '5.2.4.5')
chk('A3', 'Desviación RF (111,8 MgC/ha) frente a Asner (%)', (111.8 / asner_c - 1) * 100, 21.7, 0.05, '5.2.4.5')
chk('A4', 'Exposición con densidad Asner (M USD)', expo(A_MDD, asner_c * C2CO2, P_BASE), 358.9, 0.05, '5.2.4.5')
# --- Densidad en píxeles perdidos (epígrafe 5.2.4.6) ---
for id_, a, d, pub in [('P1', A_SINU, 177.120, 64.6), ('P2', A_SINU, 306.080, 111.6), ('P3', A_SINU, 238.041, 86.8),
                        ('P4', A_MDD, 350.326, 373.2), ('P5', A_MDD, 425.774, 453.6), ('P6', A_MDD, 379.700, 404.5)]:
    chk(id_, f'Exposición con densidad de píxeles perdidos {d} tCO2/ha', expo(a, d, P_BASE), pub, 0.05, '5.2.4.6')
# --- Sensibilidad a la etiqueta 2020 (epígrafe 5.2.4.7) ---
chk('E1', 'Sinú, exposición con etiqueta CCI 2020 (160,94 tCO2/ha)', expo(A_SINU, 160.94, P_BASE), 58.7, 0.05, '5.2.4.7')
chk('E2', 'AMdD, exposición con etiqueta CCI 2020 (467,435 tCO2/ha)', expo(A_MDD, 467.435, P_BASE), 498.0, 0.05, '5.2.4.7')
chk('E3', 'Sinú, cambio de densidad con etiqueta 2020 (%)', (160.94 / 128.2 - 1) * 100, 25.5, 0.1, '5.2.4.7')
chk('E4', 'AMdD, cambio de densidad con etiqueta 2020 (%)', (467.435 / 410.6 - 1) * 100, 13.8, 0.1, '5.2.4.7')
# --- Conversiones del módulo RF ---
chk('R1', 'RMSE 13,2 tC/ha en tCO2/ha', 13.2 * C2CO2, 48.4, 0.05, '5.2.3.1')
chk('R2', 'RMSE 13,3 tC/ha en tCO2/ha', 13.3 * C2CO2, 48.8, 0.05, 'Anexo I')
chk('R3', 'Densidad AMdD 409,8 tCO2/ha en MgC/ha', 409.8 / C2CO2, 111.8, 0.05, '5.2.4.5')
chk('R4', 'Cociente de áreas AMdD/Sinú', A_MDD / A_SINU, 2.9, 0.05, 'Anexo I')
chk('R5', 'Cociente de densidades AMdD/Sinú', 410 / 130, 3.2, 0.05, 'Anexo I')
# --- Benchmark Murray–Darling (Smith et al., 2025) ---
ha_mdb = 1.06e8
chk('B1', 'Secuestro CSIRO por ha (tCO2/ha·año)', 1054e6 / ha_mdb, 9.9, 0.05, '5.2.6; benchmark')
chk('B2', 'Stock CSIRO por ha (tCO2/ha)', 36708e6 / ha_mdb, 346, 0.5, '5.2.6; benchmark')
chk('B3', 'Retención de sedimentos CSIRO por ha (t/ha·año)', 49725e3 / ha_mdb, 0.47, 0.005, '5.2.6; benchmark')
chk('B4', 'NPP SEEA-AI frente a CSIRO (%)', (12.6 / (1054e6 / ha_mdb) - 1) * 100, 27, 0.5, 'results/BENCHMARK')

# --- Lectura económica: reducción bruta anual del componente de carbono del activo forestal frente al PIB (epígrafe 5.2.5.5) ---
# PIB de Córdoba 2024pr: 30.952 miles de millones COP (DANE, boletín PIBDEP 2024pr, 30/05/2025)
# TRM media 2024: 4.072,59 COP/USD (Banco de la República, serie histórica)
# PIB de Madre de Dios 2023: 3.381 millones S/ (BCRP, serie RD17039DA); tipo de cambio medio 2023: 3,74 S/ por USD (BCRP, PM05289PA)
# Convención de la tesis (v22): la reducción del stock se registra con lambda_R = 1; lambda_R < 1 no acota
# la reducción, solo fecha la emisión (parte emitida de inmediato frente a emisión comprometida).
ANIOS = 5                                   # cinco capas anuales de pérdida Hansen (lossyear 20-24: 2020, 2021, 2022, 2023 y 2024)
PIB_COR = 30_952e3 / 4_072.59               # millones USD
PIB_MDD = 3_381 / 3.74                      # millones USD
def pct(expo_musd, pib):                    # reducción bruta anual en % del PIB
    return expo_musd / ANIOS / pib * 100
U = '5.2.5.5'
chk('D1', 'PIB de Córdoba 2024 en millones USD', PIB_COR, 7600, 1, U)
chk('D2', 'Sinú, reducción bruta anual, escenario base (M USD)', expo(A_SINU, 130, P_BASE) / ANIOS, 9.5, 0.05, U)
chk('D3', 'Sinú, reducción bruta anual (base) en % del PIB de Córdoba', pct(expo(A_SINU, 130, P_BASE), PIB_COR), 0.12, 0.005, 'Resumen; 1.8; 5.2.5.5; 6.2.2; 7.1')
chk('D4', 'Sinú, mínimo de la Tabla 8 en % del PIB', pct(expo(A_SINU, 110, P_MIN), PIB_COR), 0.08, 0.005, 'Resumen; 5.2.5.5')
chk('D5', 'Sinú, máximo de la Tabla 8 en % del PIB', pct(expo(A_SINU, 150, P_MAX), PIB_COR), 0.17, 0.005, U)
chk('D6', 'Sinú, densidad de píxeles perdidos del módulo (238,041) en % del PIB', pct(expo(A_SINU, 238.041, P_BASE), PIB_COR), 0.23, 0.005, '5.2.5.5; 6.2.2')
chk('D7', 'Sinú, envolvente superior (306,08 tCO2/ha, 30 USD) en M USD', expo(A_SINU, 306.080, P_MAX), 134, 0.5, 'Resumen; 7.2')
chk('D8', 'Sinú, envolvente superior en % del PIB', pct(expo(A_SINU, 306.080, P_MAX), PIB_COR), 0.35, 0.005, 'Resumen; 5.2.5.5; 6.2.2; 7.1')
chk('D9', 'Sinú, envolvente: mínimo y máximo anuales (M USD), mínimo', expo(A_SINU, 110, P_MIN) / ANIOS, 6.4, 0.05, U)
chk('D10', 'Sinú, envolvente: máximo anual (M USD)', expo(A_SINU, 306.080, P_MAX) / ANIOS, 26.8, 0.05, U)
chk('D11', 'Sinú, parte emitida de inmediato con lambda_R = 0,30 en % del PIB', pct(expo(A_SINU, 130, P_BASE, 0.30), PIB_COR), 0.04, 0.005, U)
chk('D12', 'PIB de Madre de Dios 2023 en millones USD', PIB_MDD, 904, 0.5, U)
chk('D13', 'AMdD, reducción bruta anual, escenario base (M USD)', expo(A_MDD, 410, P_BASE) / ANIOS, 87, 0.5, U)
chk('D14', 'AMdD, reducción bruta anual (base) en % del PIB de Madre de Dios', pct(expo(A_MDD, 410, P_BASE), PIB_MDD), 9.7, 0.05, 'Resumen; 1.8; 5.2.5.5; 6.2.2; 7.1')
chk('D15', 'AMdD, mínimo de la Tabla A.2 en % del PIB', pct(expo(A_MDD, 390, P_MIN), PIB_MDD), 7, 0.5, U)
chk('D16', 'AMdD, máximo de la Tabla A.2 en % del PIB', pct(expo(A_MDD, 430, P_MAX), PIB_MDD), 12, 0.5, U)
chk('D17', 'AMdD, densidad de píxeles perdidos del módulo (379,7) en % del PIB', pct(expo(A_MDD, 379.700, P_BASE), PIB_MDD), 9, 0.1, '5.2.5.5; 6.2.2')
chk('D18', 'AMdD, envolvente inferior (Asner, 20 USD) en M USD', expo(A_MDD, asner_c * C2CO2, P_MIN), 287, 0.5, 'Resumen')
chk('D19', 'AMdD, envolvente inferior en % del PIB', pct(expo(A_MDD, asner_c * C2CO2, P_MIN), PIB_MDD), 6.4, 0.05, 'Resumen; 5.2.5.5; 6.2.2; 7.1')
chk('D20', 'AMdD, envolvente superior (etiqueta 2020, 30 USD) en M USD', expo(A_MDD, 467.435, P_MAX), 598, 0.5, 'Resumen')
chk('D21', 'AMdD, envolvente superior en % del PIB', pct(expo(A_MDD, 467.435, P_MAX), PIB_MDD), 13, 0.5, 'Resumen; 5.2.5.5; 6.2.2; 7.1')
chk('D22', 'AMdD, envolvente: mínimo anual (M USD)', expo(A_MDD, asner_c * C2CO2, P_MIN) / ANIOS, 57, 0.5, U)
chk('D23', 'AMdD, envolvente: máximo anual (M USD)', expo(A_MDD, 467.435, P_MAX) / ANIOS, 120, 0.5, U)
chk('D24', 'AMdD, densidad de Asner et al. al precio base en % del PIB', pct(expo(A_MDD, asner_c * C2CO2, P_BASE), PIB_MDD), 7.9, 0.05, U)
chk('D25', 'AMdD, parte emitida de inmediato con lambda_R = 0,30 en % del PIB', pct(expo(A_MDD, 410, P_BASE, 0.30), PIB_MDD), 2.9, 0.05, U)
# Cociente entre cuencas (AMdD / Sinú, en proporción al PIB)
def coc(e_mdd, e_sinu):
    return pct(e_mdd, PIB_MDD) / pct(e_sinu, PIB_COR)
chk('D26', 'Cociente entre cuencas, densidad media de cuenca (base)', coc(expo(A_MDD, 410, P_BASE), expo(A_SINU, 130, P_BASE)), 78, 0.5, '5.2.5.5; 6.2.2')
chk('D27', 'Cociente entre cuencas, media de cuenca con etiqueta 2020', coc(expo(A_MDD, 467.435, P_BASE), expo(A_SINU, 160.94, P_BASE)), 71, 0.5, U)
chk('D28', 'Cociente entre cuencas, píxeles perdidos: mínimo (ESA CCI)', coc(expo(A_MDD, 425.774, P_BASE), expo(A_SINU, 306.080, P_BASE)), 34, 0.5, '5.2.5.5; 6.2.2')
chk('D29', 'Cociente entre cuencas, píxeles perdidos: máximo (GEDI)', coc(expo(A_MDD, 350.326, P_BASE), expo(A_SINU, 177.120, P_BASE)), 49, 0.5, '5.2.5.5; 6.2.2')
# Precio observado: impuesto colombiano al carbono (DIAN, Resolución 000007 de 31/01/2024): 25.799,56 COP/tCO2e
TAX_USD = 25_799.56 / 4_072.59
chk('D30', 'Impuesto colombiano al carbono 2024 en USD/tCO2', TAX_USD, 6, 0.5, U)
chk('D31', 'Sinú, reducción bruta anual al precio del impuesto colombiano en % del PIB', pct(expo(A_SINU, 130, TAX_USD), PIB_COR), 0.03, 0.005, U)
chk('D32', 'Factor de las ratios con coste social del carbono de 185 USD/tCO2', 185 / P_BASE, 7, 0.5, U)
chk('D33', 'Sinú, exposición con densidad oficial IDEAM, redondeada (M USD)', expo(A_SINU, 142.047, P_BASE), 52, 0.5, '5.2.4.5')
# Recálculo a resolución nativa (gee/radd_hansen_recalculo.js, ejecutado en diciembre de 2026; v1.5):
# RADD con la última versión de la colección en su malla de 10 m, Hansen en la suya e intersección espacial.
chk('D34', 'Sinú, escenario RADD (5.763 ha) en M USD', expo(R_SINU, 130, P_BASE), 18.7, 0.05, '5.2.4')
chk('D35', 'Sinú, escenario RADD en % del PIB', pct(expo(R_SINU, 130, P_BASE), PIB_COR), 0.05, 0.005, '5.2.5.5')
chk('D39', 'AMdD, escenario RADD (41.814 ha) en M USD', expo(R_MDD, 410, P_BASE), 428.6, 0.05, '5.2.4.3')
chk('D40', 'AMdD, escenario RADD en % del PIB', pct(expo(R_MDD, 410, P_BASE), PIB_MDD), 9.5, 0.05, '5.2.5.5')
chk('D41', 'AMdD, parte de la pérdida Hansen confirmada por RADD (%)', I_MDD / A_MDD * 100, 56, 0.5, '5.2.4.3; 6.2.2')
chk('D42', 'Sinú, parte de la pérdida Hansen confirmada por RADD (%)', I_SINU / 14_604 * 100, 12, 0.5, '5.2.4; 6.2.2')
chk('D43', 'AMdD, exceso de la suma a 100 m sobre la malla nativa (%)', (A_MDD_100M / A_MDD - 1) * 100, 34, 0.5, '5.2.4.3; 5.2.7')
chk('D44', 'AMdD, razón RADD/Hansen a resolución nativa', R_MDD / A_MDD, 0.98, 0.005, '5.2.4.3; 6.2.2')
chk('D45', 'Sinú, razón RADD/Hansen', R_SINU / A_SINU, 0.40, 0.005, '6.2.2')
chk('D46', 'AMdD, pérdida Hansen en % de la cuenca (3.518.322 ha)', A_MDD / 3_518_322 * 100, 1.2, 0.05, '5.2.5.1')
chk('D47', 'AMdD, área quemada MODIS (2.757 ha) en % de la pérdida Hansen', 2_757 / A_MDD * 100, 6.5, 0.05, 'Anexo I')
chk('D48', 'AMdD, exposición con densidad de píxeles perdidos y etiqueta 2020 (436,39 tCO2/ha)', expo(A_MDD, 436.39, P_BASE), 464.9, 0.05, '5.2.4.7')
# Biomasa subterránea omitida (IPCC 2006, vol. 4, cuadro 4.4): R/(1+R)
chk('D36', 'Biomasa subterránea omitida con razón raíz-tallo 0,20 (% de la biomasa total)', 0.20 / 1.20 * 100, 17, 0.5, '4.3.6.7')
chk('D37', 'Biomasa subterránea omitida con razón raíz-tallo 0,37 (% de la biomasa total)', 0.37 / 1.37 * 100, 27, 0.5, '4.3.6.7')
chk('D38', 'Cociente de densidades en píxeles perdidos AMdD/Sinú', 379.700 / 238.041, 1.6, 0.05, 'Anexo I')

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verificacion_cifras.csv')
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
malas = [r for r in filas if not r['coincide']]
print(f'{len(filas)} cifras verificadas; {len(filas) - len(malas)} coinciden con la tesis.')
for r in malas:
    print('NO COINCIDE:', r['id'], r['descripcion'], r['calculado'], 'vs', r['publicado'])
sys.exit(1 if malas else 0)
