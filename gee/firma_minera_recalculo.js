// =====================================================================
// TESIS DOCTORAL · SEEA-AI · Ivan Vilar Ramírez
// Script: firma_minera_recalculo.js
// Qué hace: recalcula en la malla nativa de Hansen (~30 m) la pérdida con firma
//   espectral minera probable del Alto Madre de Dios (Hansen 2020-2024 ∩ B11 > 0,25
//   ∩ NDVI < 0,3) y, en la malla de MODIS, el área quemada MCD64A1 2020-2024.
//   La primera parte reproduce sin cambios el compuesto Sentinel-2 de
//   validation_madre_de_dios.js.
// Estado: EJECUTADO en diciembre de 2026 (v1.5-deposito). Resultado: 1.964 ha de
//   pérdida con firma minera (1.371 ha con la suma a 100 m de v1.4) y 2.694 ha de
//   área quemada (2.757 ha a 500 m, cifra que mantiene la tesis).
// Dónde se usa en la tesis: epígrafes 5.2.4.3 y 5.2.5.5; Tablas 9 y A.1; Anexo I.
// Ejecución: Google Earth Engine Code Editor. Exporta dos tablas a Drive
//   (carpeta SEEA_AI_VALIDATION).
// =====================================================================
// =====================================================
// SEEA-AI | ALTO MADRE DE DIOS — full account  |  2020 vs 2024
// Mirror of validation_sinu.js, re-localized for southwestern Amazonia:
//   - condition reference REF_HIGH = 0.85 (same as tropical Sinú; adjust if
//     your own Amazonian reference criterion differs)
//   - RADD/GFW alerts INCLUDED (same 'sa' = South America filter, unchanged)
//   - Amazonian DRY-SEASON window = Jun-Sep (NOT Dec-Mar like the Caribbean
//     Sinú) — VERIFY against your own clean-composite criteria
// PRIMARY: Sentinel-2 SR | VERIFY: Landsat 8 + Hansen + RADD + MODIS Burned
// Carbon (AGB tCO2/ha): paste in the result printed by rf_biomass_mdb_to_madrededios.js
// (RF_AGB_MdD_2020_tCO2_ha, RF_AGB_MdD_2024_tCO2_ha) once you run it.
// =====================================================

// 0) AOI — same basin used in rf_biomass_mdb_to_madrededios.js (Pfafstetter prefix match)
// FIX (post first run): MAIN_BAS groups ALL sub-basins draining to the same
// terminal outlet. Madre de Dios is a tributary of the Amazon mainstem, so
// MAIN_BAS pulled in the entire upstream Amazon network (~5.9M km2 on the
// first run) and every reduceRegion() below timed out. Use the same
// PFAF_ID-prefix selection on hybas_8 as rf_biomass_mdb_to_madrededios.js instead — copy
// the same PREFIX_LEN value you settled on there.
var hb8 = ee.FeatureCollection('WWF/HydroSHEDS/v1/Basins/hybas_8')
  .map(function (f) { return f.set('PFAF_STR', ee.Number(f.get('PFAF_ID')).format()); });
var seed = ee.Feature(hb8.filterBounds(ee.Geometry.Point([-71.0, -12.8])).first());
var seedPfaf = ee.String(seed.get('PFAF_STR'));
var PREFIX_LEN = 7;   // matches rf_biomass_mdb_to_madrededios.js run 2 (run 1 @ 6 gave 125,554 km2)
var seedPrefix = seedPfaf.slice(0, PREFIX_LEN);
var mdd = hb8.filter(ee.Filter.stringStartsWith('PFAF_STR', seedPrefix));
var aoi = mdd.geometry();
print('MdD basin area km2 (adopted: PREFIX_LEN=7 -> ~35,183 km2, see VALIDATION_RESULTS.md)',
  aoi.area(1).divide(1e6));

var W20 = ['2020-06-01', '2020-09-30'];                  // Amazonian dry season — VERIFY
var W24 = ['2023-06-01', '2023-09-30'];
var REF_HIGH = 0.85, REF_LOW = 0.05;                      // same as tropical Sinú
var TCO2 = 44 / 12;

// ----- helpers (identical to validation_sinu.js) -----
var CSPLUS = ee.ImageCollection('GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED');
function s2(win) {
  return ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
    .filterBounds(aoi).filterDate(win[0], win[1])
    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 70))
    .linkCollection(CSPLUS, ['cs_cdf'])
    .map(function (i) {
      return i.updateMask(i.select('cs_cdf').gte(0.6))
        .select(['B2', 'B3', 'B4', 'B8', 'B11', 'B12']).divide(10000);
    });
}
function meanBand(img, band, scale, name) {
  print(name, img.reduceRegion({reducer: ee.Reducer.mean(), geometry: aoi, scale: scale,
    maxPixels: 1e13, bestEffort: true, tileScale: 16}).get(band));
}
function areaHa(img, scale, name) {
  print(name, img.selfMask().multiply(ee.Image.pixelArea()).divide(1e4)
    .reduceRegion({reducer: ee.Reducer.sum(), geometry: aoi, scale: scale,
      maxPixels: 1e13, bestEffort: true, tileScale: 16}).values().get(0));
}

// 1) SENTINEL-2 — RGB, NDVI, CONDITION, change
var c20 = s2(W20).median().clip(mdd);
var c24 = s2(W24).median().clip(mdd);

var land = c20.normalizedDifference(['B3', 'B11']).gt(0)
  .or(c24.normalizedDifference(['B3', 'B11']).gt(0)).not();

var nd20 = s2(W20).map(function (i) { return i.normalizedDifference(['B8', 'B4']).rename('NDVI'); })
  .mean().updateMask(land);
var nd24 = s2(W24).map(function (i) { return i.normalizedDifference(['B8', 'B4']).rename('NDVI'); })
  .mean().updateMask(land);
var cond20 = nd20.subtract(REF_LOW).divide(REF_HIGH - REF_LOW).clamp(0, 1).rename('C');
var cond24 = nd24.subtract(REF_LOW).divide(REF_HIGH - REF_LOW).clamp(0, 1).rename('C');
var dNDVI = nd24.subtract(nd20).rename('dNDVI');

// ---- Recálculo nativo: pérdida con firma minera (malla de Hansen) y área quemada (malla de MODIS) ----
var gfc = ee.Image('UMD/hansen/global_forest_change_2024_v1_12');
var pH = gfc.projection();
var hansen = gfc.select('lossyear').gte(20).and(gfc.select('lossyear').lte(24)).unmask(0);
var mining = hansen.and(c24.select('B11').gt(0.25).and(nd24.lt(0.3)).unmask(0)).rename('m');
var ha = ee.Image.pixelArea().divide(1e4);
var t1 = ha.updateMask(mining).rename('ha').reduceRegions({collection: mdd, reducer: ee.Reducer.sum(), crs: pH, tileScale: 16});
Export.table.toDrive({collection: t1, description: 'mdd_MiningLike_ha_nativo', folder: 'SEEA_AI_VALIDATION', selectors: ['HYBAS_ID', 'sum']});
var burned = ee.ImageCollection('MODIS/061/MCD64A1').filterDate('2020-01-01', '2024-12-31').select('BurnDate').max().gt(0).unmask(0);
var pB = ee.ImageCollection('MODIS/061/MCD64A1').first().projection();
var t2 = ha.updateMask(burned).rename('ha').reduceRegions({collection: mdd, reducer: ee.Reducer.sum(), crs: pB, tileScale: 16});
Export.table.toDrive({collection: t2, description: 'mdd_Burned_ha_nativo', folder: 'SEEA_AI_VALIDATION', selectors: ['HYBAS_ID', 'sum']});
