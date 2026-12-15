# Reproducción de las fases 1 y 2

Desde la raíz del proyecto, con Python 3.12 y un entorno virtual activo, ejecutar en orden.

```bash
python -m pip install -r requirements.txt
python scripts/01_validacion.py
python scripts/02_procesamiento.py
python -m unittest discover -s scripts -v
```

La primera fase genera results/auditoria_2026.md. La segunda vuelve a validar antes de escribir los CSV en data/processed. Una excepción indica fallo. En ese caso cualquier salida previa corresponde a otra ejecución. Las firmas de scripts/ensayo.py fijan los dos Excel publicados en 497e50a. Para cambiar de versión hay que revisar el diccionario, documentar las diferencias y actualizar firmas, controles y pruebas.

## Uso de las tablas

CSV en UTF-8, separador coma, decimales con punto, fechas ISO y vacíos para datos ausentes o no aplicables. Conservar las claves como texto.

- ue_2026.csv tiene una fila por ue_id. Usar esta tabla para el DBCA. Los conteos sin bulbos valen cero y los promedios individuales quedan vacíos. fichas_por_100 y con_dientes_por_100 usan la siembra como denominador. sin_dientes_pct usa las fichas asignadas, en escala de 0 a 100. El rendimiento se calcula con peso inicial y área. Las medias de rasgos individuales se calculan dentro de parcela.
- cosechas_2026.csv tiene dos filas por ue_id y una por cosecha_id. cambio_conteo y diferencia_peso_g se calculan en sentido fichas menos lote inicial. Sin fichas, el peso individual agregado queda vacío. No sumar masas de ambos momentos.
- bulbos_2026.csv tiene una fila por id_bulbo. Vincular por cosecha_id y ue_id. No sumar pesos de lote después de repetirlos por bulbo. indice_forma es el diámetro polar dividido entre el ecuatorial. con_dientes y varios_dientes indican al menos uno y al menos dos, respectivamente. x_registrada indica presencia de X. numero_repetido identifica números locales repetidos dentro de una cosecha. Todos estos indicadores binarios usan 1 para presencia y 0 para ausencia.

La validación automática verifica consistencia interna. Las anotaciones pendientes requieren cotejo documental. No se han realizado pruebas de hipótesis.

## Fase 3 · Estadística descriptiva

Ejecutar `python scripts/03_descriptivos.py` con las dependencias de requirements.txt. El script vuelve a validar y procesar los Excel fijados, evitando depender de cambios manuales en los CSV. Genera siete tablas en CSV y un Excel con guía en results/fase3, además de un PDF de cuatro páginas y los PNG individuales en figures/fase3. Los intervalos t son descriptivos, con cada parcela como observación y sin ajuste por multiplicidad. Los resúmenes dentro de parcela describen submuestras y omiten inferencia. Las conclusiones corresponden solo a este ensayo.

## Fase 4 · Productividad

Ejecutar `python scripts/04_productividad.py` y `python -m unittest discover -s scripts -v`. El análisis parte de los lotes originales validados, suma ambas fechas y conserva los dos ceros. Los resultados se guardan en results/fase4 y figures/fase4. La guía del Excel detalla la interpretación y las condiciones de las pruebas.

El modelo aditivo de bloques fijos supone errores independientes de varianza común. Se usa el error del DBCA para Tukey. La prueba complementaria de aleatorización usa 99 999 permutaciones dentro de bloques con semilla 2026, suponiendo sorteo irrestricto e independiente por bloque. La suma de cuadrados de totales por tratamiento tiene el mismo orden que F en este diseño. Se usan unidades enteras de medio gramo para comparar empates. No se ha verificado el mecanismo del sorteo original. El informe contiene interpretación específica de esta versión del ensayo.

## Fase 5 · Establecimiento documentado

Ejecutar `python scripts/05_establecimiento.py` y `python -m unittest discover -s scripts -v`. Se generan siete CSV, Excel y PDF en results/fase5, junto con las figuras en figures/fase5. Se requieren también los módulos de validación y fase 4.

Cada celda del DBCA aporta una tasa por 100 sembrados. El análisis principal prioriza fichas y la sensibilidad repite con el recuento inicial. Se aplica Holm a las pruebas globales del conteo documentado y el de fichas con al menos un diente, adelantando este último contraste de la fase 6. Los p de permutación se ajustan por separado, condicionados al sorteo libre dentro de bloque. Las comparaciones de Tukey son exploratorias y se ajustan dentro de cada fuente. El modelo cuasibinomial usa IRLS y dispersión de Pearson. El complemento de la tasa no estima mortalidad. Los textos del PDF corresponden a las fuentes fijadas.

## Fase 6 · Diferenciación y calibre

Ejecutar `python scripts/06_morfologia.py` y `python -m unittest discover -s scripts -v` desde la raíz. El Excel, los CSV y el PDF se escriben en results/fase6 y las figuras en figures/fase6. Los textos del informe corresponden a las fuentes verificadas de 2026.

En [el ensayo de 2025](https://github.com/elviarlo-code/ajo-exp-2025-adaptabilidad-01/tree/b1be5e3538c19a5dbb87a69705a8248db79de595), data/raw/calibre_mercosur_coma.csv define seis intervalos enteros inclusivos. scripts/agregar_calibre.py trunca el ancho hacia abajo. scripts/generar_parcelas_cuantitativas.py fija el umbral en calibre 5. Aplicamos esa convención al diámetro ecuatorial a 30 días y conservamos la medida original. Por ejemplo, 45,99 mm pertenece a C4 y 46,00 mm a C5.

El análisis por bloques de fase 5 se amplía con medias y Tukey para al menos un diente por 100 sembrados. Las submuestras individuales se agrupan por parcela para la biometría. La hoja Umbral muestra fracciones agrupadas por cultivar, mientras que Cultivares promedia porcentajes por parcela productiva. La marca X y el criterio opcional de varios dientes se cruzan con el tamaño como escenarios descriptivos. Ninguno acredita sanidad ni venta. La frecuencia escasa de C5+ y la selección visual para exposición desaconsejan inferir diferencias comerciales del lote completo.

## Fase 7 · Integración

Ejecutar `python scripts/07_integracion.py` y `python -m unittest discover -s scripts -v`. Se recalculan los resultados desde los Excel y la tabla de 2025. Ver results/fase7, figures/fase7 y manuscript/integracion_2026.md. El texto interpretativo corresponde a las fuentes fijadas. Los puestos de sensibilidad se calculan con tres bloques y los de síntesis con cuatro.
