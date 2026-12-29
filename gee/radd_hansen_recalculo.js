// =====================================================================
// TESIS DOCTORAL · SEEA-AI · Ivan Vilar Ramírez
// Script: radd_hansen_recalculo.js
// Qué hace: recálculo corregido de las superficies de perturbación 2020-2024
//   (alertas RADD confirmadas, pérdida Hansen GFC y su intersección) en el río
//   Sinú y en el Alto Madre de Dios, a resolución nativa.
// Estado: EJECUTADO en diciembre de 2026 (versión v1.5-deposito), con la versión
//   sa_20261212 de la colección RADD. De él proceden las superficies de pérdida
//   Hansen y de alertas RADD del Alto Madre de Dios, la superficie RADD del Sinú
//   y las intersecciones (datos/resultados_gee/recalculo_radd_hansen_subcuencas.csv).
//   Resultado: la suma a 100 m de los scripts originales sobrestimaba las
//   superficies del Alto Madre de Dios (Hansen: 57.141 ha frente a 42.617 ha en
//   malla nativa; RADD: 148.930 ha frente a 41.814 ha).
// Dónde se usa en la tesis: epígrafes 5.2.4, 5.2.4.3, 5.2.7 y 6.2.2; Tablas 7, 9 y A.1.
// Ejecución: Google Earth Engine Code Editor. Exporta tablas a Drive
//   (carpeta SEEA_AI_VALIDATION); poner CUENCA = 'sinu' o 'mdd'.
//
// Qué corrige respecto de validation_sinu.js, validation_madre_de_dios.js y
// sinu_change_2020_2024.js:
//   1) RADD: se toma la imagen más reciente de la colección con first(), como
//      indica el proveedor, en lugar de sort(descendente).mosaic(), que deja en
//      cada píxel la versión más antigua con dato.
//   2) Escala: RADD se suma en su malla nativa de 10 m y Hansen en la suya
//      (~30 m), por subcuencas, en lugar de sumar a 100 m.
//   3) Se calcula la intersección espacial Hansen ∩ RADD y la pérdida Hansen
//      dentro del dominio de RADD (bosque húmedo tropical primario).
//   4) Diagnóstico 2 × 2 (composición antigua / nueva × 100 m / 10 m), para
//      separar el efecto de la versión del efecto de la escala.
// =====================================================================

var CUENCA = 'mdd';   // 'mdd' = Alto Madre de Dios; 'sinu' = río Sinú

// ----- Área de estudio: mismas delimitaciones que los scripts originales -----
var cuencas;
if (CUENCA === 'mdd') {
  var hb8 = ee.FeatureCollection('WWF/HydroSHEDS/v1/Basins/hybas_8')
    .map(function (f) { return f.set('PFAF_STR', ee.Number(f.get('PFAF_ID')).format()); });
  var seed = ee.Feature(hb8.filterBounds(ee.Geometry.Point([-71.0, -12.8])).first());
  var prefix = ee.String(seed.get('PFAF_STR')).slice(0, 7);          // PREFIX_LEN = 7
  cuencas = hb8.filter(ee.Filter.stringStartsWith('PFAF_STR', prefix));
} else {
  // Sinú: misma delimitación que validation_sinu.js (hybas_7, MAIN_BAS).
  var hb7 = ee.FeatureCollection('WWF/HydroSHEDS/v1/Basins/hybas_7');
  var seedS = ee.Feature(hb7.filterBounds(ee.Geometry.Point([-75.88, 8.75])).first());
  cuencas = hb7.filter(ee.Filter.eq('MAIN_BAS', seedS.get('MAIN_BAS')));
}
var aoi = cuencas.geometry();
print('Superficie km2 (debe coincidir con la tesis: 35.183 MdD; 14.065 Sinú)', aoi.area(1).divide(1e6));

// ----- RADD: última versión, sin mosaic() -----
var raddCol = ee.ImageCollection('projects/radar-wur/raddalert/v1')
  .filterMetadata('geography', 'equals', 'sa');
var alertCol = raddCol.filterMetadata('layer', 'contains', 'alert');
print('RADD: número de imágenes de alerta en la colección', alertCol.size());
print('RADD: fechas de las versiones', alertCol.aggregate_array('system:time_end')
  .map(function (t) { return ee.Date(t).format('YYYY-MM-dd'); }));
var raddLast = ee.Image(alertCol.sort('system:time_end', false).first());
print('RADD: versión usada', raddLast.id(), raddLast.date());
var p10 = raddLast.select('Alert').projection();                     // malla nativa de 10 m
var yy = raddLast.select('Date').divide(1000).floor();
var raddC = raddLast.select('Alert').eq(3).and(yy.gte(20)).and(yy.lte(24)).unmask(0).rename('radd');
var baseline = ee.Image(raddCol.filterMetadata('layer', 'contains', 'forest_baseline').first())
  .unmask(0).gt(0).rename('base');                                   // dominio de RADD

// ----- Hansen: malla nativa -----
var gfc = ee.Image('UMD/hansen/global_forest_change_2024_v1_12');
var pH = gfc.projection();
var hansen = gfc.select('lossyear').gte(20).and(gfc.select('lossyear').lte(24)).unmask(0).rename('hansen');

// ----- Suma de hectáreas por subcuenca, en la malla indicada -----
var ha = ee.Image.pixelArea().divide(1e4);
function sumBy(img, proj, name) {
  var t = ha.updateMask(img).rename(name).reduceRegions({
    collection: cuencas, reducer: ee.Reducer.sum(), crs: proj, tileScale: 16});
  Export.table.toDrive({collection: t, description: CUENCA + '_' + name,
    folder: 'SEEA_AI_VALIDATION', selectors: ['HYBAS_ID', 'sum']});
}
sumBy(hansen, pH, 'Hansen_ha_nativo');
sumBy(raddC, p10, 'RADD_ha_10m');
sumBy(raddC.and(hansen), p10, 'Hansen_y_RADD_ha');
sumBy(hansen.and(raddC.not()), p10, 'Solo_Hansen_ha');
sumBy(raddC.and(hansen.not()), p10, 'Solo_RADD_ha');
sumBy(hansen.and(baseline), p10, 'Hansen_en_dominio_RADD_ha');

// ----- Diagnóstico 2 × 2: composición antigua frente a nueva, 100 m frente a 10 m -----
var raddOld = alertCol.filterBounds(aoi).sort('system:time_end', false).mosaic();
var yyOld = raddOld.select('Date').divide(1000).floor();
var raddOldC = raddOld.select('Alert').eq(3).and(yyOld.gte(20)).and(yyOld.lte(24)).unmask(0).rename('radd_old');
sumBy(raddOldC, p10, 'RADD_mosaic_ha_10m');
function sum100(img, name) {     // reproduce la suma a 100 m de los scripts originales
  var v = ha.updateMask(img).reduceRegion({reducer: ee.Reducer.sum(), geometry: aoi,
    scale: 100, maxPixels: 1e13, tileScale: 16, bestEffort: true});
  print(name, v);
}
sum100(raddOldC, 'RADD_mosaic_ha_100m (cifra de v1.4: 148.930 MdD)');
sum100(raddC, 'RADD_first_ha_100m');

// ----- Exportación a resolución nativa (si las tablas agotan el tiempo, sumar en local) -----
Export.image.toDrive({image: raddC.toByte(), description: CUENCA + '_RADD_2020_2024_10m',
  region: aoi, crs: p10, maxPixels: 1e13, folder: 'SEEA_AI_VALIDATION'});

// Lectura (resultado de la ejecución de diciembre de 2026): RADD_ha_10m (41.814 ha en el Alto
// Madre de Dios) queda muy por debajo de la suma a 100 m (148.930 ha), de modo que el exceso se
// debía a la escala de la suma. La comparación entre RADD_mosaic_ha_10m (19.775 ha) y RADD_ha_10m
// aísla el efecto de la versión de la colección, que actúa en sentido contrario.
