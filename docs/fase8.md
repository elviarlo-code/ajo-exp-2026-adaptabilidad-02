# Continuidad de la fase 8

El informe parcial de gestión del rendimiento del 30/09/2026 (pp. 2–5) documenta arado, surcado, control de malezas, trampas cromáticas y biocidas. En data/metadata se transcribieron riegos (p. 3) y aplicaciones (p. 5). Ambas tablas llevan el identificador 26_101_T1_DONAJUS. El alcance de las aplicaciones de fertilizantes sigue pendiente de confirmación. Las cantidades de producto son las de las filas impresas. La suma de nitrato de calcio es 0,11 kg según el detalle y el gráfico.

## Datos confirmados por el responsable

Prevalece la fecha de las 24 fichas, 17/04/2026, sobre el 21/04 citado en el informe parcial. Con la siembra como día cero, las cosechas del 16/09 y 15/10 corresponden a 152 y 181 días después de la siembra.

El volumen correcto es 15,768 m³ por parcela en 29 riegos, del 20/04 al 20/08. Se calculó con 73 h × 0,06 L/s × 3,6. Para las 24 parcelas equivale a 378,432 m³. Los 4,38 m³ del parte original se conservan únicamente como antecedente.

Ejecutar `python scripts/08_riegos.py` tras la fase 2. En [riegos_2026.csv](../data/processed/riegos_2026.csv) usar `volumen_m3_por_parcela` para el análisis. La columna `volumen_reportado_m3` reproduce el parte sin corregir.

## Pendientes

1. Incorporar clima diario con estación, cobertura, unidades y faltantes, y suelo de Vista Florida con fecha, profundidad y método. No trasladar la conductividad de Íllimo a Picsi. Verificar manejo posterior al corte.
2. Armonizar área, material y momento de pesaje con 2025. Comparar descriptivamente. Un sitio por campaña no identifica un efecto aislado de la siembra.
