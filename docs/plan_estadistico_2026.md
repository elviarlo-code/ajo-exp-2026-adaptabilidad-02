# Ajo 2026 · Plan de análisis estadístico

**INIA · EEA Vista Florida, Picsi, Lambayeque**  
Siembra del 17 de abril de 2026 · Propuesta para revisión antes de la inferencia

## 1. Decisión agronómica

¿Qué cultivares conviene volver a ensayar bajo siembra temprana en Vista Florida? Propongo priorizar la producción total por superficie. Complementarla con el establecimiento hasta cosecha, la diferenciación de dientes y la morfología de los bulbos evaluados. Un cultivar puede producir mucho peso y pocos bulbos diferenciados.

El plan se formula después de conocer descriptivos. Documentar esta circunstancia y fechar cualquier modificación posterior. La evidencia corresponde a una localidad y una campaña. Para recomendar adaptación estable se necesitarían otras campañas y ambientes.

## 2. Diseño y datos comprobados

Diseño de bloques completos al azar. Seis cultivares, cuatro bloques, una parcela por combinación. La parcela es la unidad experimental. Hay 100 dientes sembrados y 6 m² por parcela. Las dos fechas son recolecciones de la misma unidad. Los bulbos son submuestras.

Se verificaron 24 parcelas, 48 registros de cosecha y 714 identificadores individuales únicos. Los conteos por cosecha de la versión 6 coinciden con las fichas asignadas. Las parcelas 101 y 201 tienen mortalidad total. Se conservan sus ceros en producción y conteo. Las medidas por bulbo están indefinidas en ambas.

### Punto de partida descriptivo

| Cultivar | Fichas | Sin dientes | Con dientes | Peso inicial (g) |
|:---|---:|---:|---:|---:|
| INIA 105 Donajus | 64 | 1 | 63 | 685,5 |
| Blanco INIA | 205 | 105 | 100 | 4 473,0 |
| Chino | 112 | 6 | 106 | 2 625,0 |
| Kyan | 58 | 1 | 57 | 887,0 |
| Santeño | 182 | 0 | 182 | 3 562,0 |
| Cañetano | 93 | 5 | 88 | 1 397,5 |
| **Total** | **714** | **118** | **596** | **13 630,0** |

Los conteos suman fichas asignadas. El peso corresponde a lotes completos, incluidos descartes y los bulbos posteriormente identificados como material de exposición. Las columnas tienen coberturas diferentes. Evitar dividir ese peso entre las fichas asignadas. Estos totales no prueban diferencias entre cultivares.

## 3. Métodos por objetivo

### A. Productividad total · Variable principal propuesta

Sumar ambos pesajes de lote por parcela y dividir los gramos entre 600 para expresar t/ha. Analizar una sola escala. Conservar los ceros reales. No convertir estos valores en rendimiento comercial.

Ajustar un modelo lineal aditivo de rendimiento en función del cultivar y el bloque como efectos fijos. El ANOVA del diseño completo tiene 5 grados de libertad para cultivar, 3 para bloque y 15 residuales. Sin réplica por celda, la interacción cultivar por bloque no se separa del error.

Usar como contraste global principal una prueba de aleatorización con el estadístico F de cultivar ajustado por bloque, si se confirma la aleatorización libre dentro de cada bloque. Bajo la hipótesis nula estricta de ausencia de efecto, permutar las seis etiquetas dentro de cada bloque, nunca los bulbos. Realizar 99 999 sorteos con semilla 2026 y calcular p como (1 + número de F simuladas al menos tan grandes como la observada) / 100 000. Si hubo restricciones, reproducirlas. Si se desconoce la asignación, declarar el análisis basado en el modelo y su limitación.

Mostrar los cuatro valores por cultivar, medias ajustadas e intervalos del 95 %. Revisar residuos frente a ajustados, gráfico cuantil-cuantil e influencia por parcela. Repetir descriptivamente omitiendo cada bloque por turno para evaluar estabilidad. No eliminar observaciones por su influencia.

Fijar alfa bilateral de 0,05 para la familia principal. Si el contraste global es significativo y los supuestos del modelo son razonables, presentar las 15 diferencias por pares con intervalos simultáneos de Tukey al 95 %. Si hay heterogeneidad grave, mantener la prueba global válida por diseño y presentar diferencias descriptivas con cautela. Un resultado impreciso no demuestra equivalencia.

### B. Supervivencia y formación de bulbos · Alcance del conteo

Priorizar por parcela el número de fichas asignadas por 100 dientes sembrados. El agregado es 714/2 400 = 29,75 %. Denominarlo bulbos documentados por 100 dientes. La selección visual de 29 bulbos sin parcela y la diferencia neta adicional de 67 entre las 743 fichas y el conteo original de 810 impiden identificar la supervivencia exacta por parcela. Excluir los 29 de todos los análisis individuales. No imputar su origen.

Como cada planta sobreviviente formó un bulbo, la supervivencia a cosecha y la formación de bulbo entre sobrevivientes no aportan dos respuestas independientes. Sin censo de emergencia no se puede separar la falta de emergencia de la mortalidad posterior. El complemento de 29,75 % no estima mortalidad.

Comparar las tasas documentadas por parcela con ajuste por bloque y permutaciones según el diseño. Expresar efectos en puntos porcentuales. Como análisis secundario, ajustar un modelo cuasibinomial con enlace logit, éxitos iguales al número asignado y denominador 100. Revisar sobredispersión y separación. Si el ajuste es inestable, conservar el análisis por parcela. No suponer 2 400 réplicas independientes.

Repetir con el conteo inicial por parcela como sensibilidad, separado del análisis prioritario. Informar si cambian orden, diferencias o conclusiones. El 33,75 % inicial tampoco es un valor validado. Los intervalos del modelo no resuelven el error de registro.

### C. Diferenciación de dientes · Indicador agronómico complementario

Contar por parcela los bulbos con al menos un diente por 100 sembrados. Esta medida integra cantidad y diferenciación, incluye las 24 parcelas y admite ceros reales. Comparar por bloques igual que el conteo documentado. Una ficha con un diente acredita el registro de uno, sin demostrar segmentación múltiple. Presentar además la proporción con dos o más dientes.

Como descripción condicional, calcular en cada parcela con bulbos la fracción con cero dientes y la distribución de dientes entre los positivos. Distinguir el guion confirmado como cero en la columna de dientes de una fila sin mediciones. Informar las parcelas y los bulbos disponibles por cultivar. No convertir parcelas sin cosecha en 0 % de diferenciación.

### D. Morfología, calidad y fechas · Análisis exploratorio

Para cada una de las 22 parcelas con bulbos calcular media, mediana, rango intercuartílico y tamaño de muestra del peso individual a los 30 días, diámetro ecuatorial, diámetro polar y número de dientes. Agrupar ambas cosechas por parcela antes de comparar. Mostrar puntos por parcela y distribuciones individuales. Dar el mismo peso a cada parcela al resumir medias por cultivar.

Si interesa cuantificar contrastes condicionales, ajustar modelos lineales de medias por parcela con cultivar y bloque, comprobar rango y residuos y comunicar intervalos exploratorios. Donajus y Kyan tienen tres parcelas productivas cada uno. La exclusión selectiva de bulbos de exposición y las parcelas sin producción limitan la generalización. Evitar interpretar esos contrastes como efectos causales en las 24 parcelas.

Describir la frecuencia de marca X por parcela. No equiparar ausencia de X con calidad comercial ni cero dientes con descarte. Solo estimar categorías comerciales tras documentar criterios de calibre, sanidad y clasificación. No extrapolar peso comercial de las fichas al lote.

Resumir la fracción del peso inicial obtenida en la primera cosecha sobre el total de la parcela cuando este sea positivo. Mostrar ambas fechas por parcela. El intervalo de 30 días entre pesaje del lote y medición individual impide atribuir las diferencias exclusivamente a deshidratación sin material pareado.

### E. Ambiente y comparación interanual

Al disponer de clima y suelo, resumir temperatura, lluvia y propiedades del suelo por periodo y documentar procedencia, unidades y ausencias. Una serie meteorológica compartida no aporta 24 ambientes independientes. Para 2025–2026 armonizar cultivares, área y estado de pesaje. Comparar descriptivamente. No aislar el efecto de la fecha de siembra de los cambios de suelo y clima.

## 4. Hoja de ruta y criterios de avance

1. **Fijar las fuentes.** Usar en data/raw únicamente 01_Evaluacion_UE_ajo_2026_v6.xlsx y 02_Bulbos_ajo_2026_estadistica_v2.xlsx del commit 497e50a. Registrar versiones y sumas de verificación. Evitar incorporar versiones anteriores.
2. **Auditar y documentar.** Validar claves, fechas, unidades, ceros y rangos. Mantener los dos números 09 de 205 C2 con identificadores distintos. Cotejar las lecturas tenues y documentar 301 C1, 305 C2 y 406 C2. Revisar grandes discrepancias en 204, 306 y 405 C2. Registrar decisiones en docs. No ajustar pesos para cerrar diferencias.
3. **Construir las tablas.** Generar en data/processed tres CSV vinculados por ue_id y cosecha_id. Partir de las 24 parcelas e incorporar las mediciones por unión izquierda. Exigir 24, 48 y 714 filas, 2 400 dientes, 144 m², 13 630 g iniciales y 596 fichas con dientes. Detener el cálculo si falla una clave o cambia un total sin documentación.
4. **Explorar.** Producir en figures el plano por bloque y parcela, puntos de rendimiento por cultivar, conteos originales frente a asignados y perfiles de diferenciación. Mostrar los ceros. Revisar la asignación aleatoria y cerrar la definición del desenlace principal antes de contrastar.
5. **Estimar y contrastar.** Ejecutar primero productividad. Después, conteos y diferenciación. Para las dos pruebas globales secundarias aplicar Holm en conjunto. Mantener el resto exploratorio. Guardar en results estimaciones, intervalos, valores p, diagnósticos y sensibilidad. Interpretar diferencias agronómicas en unidades originales.
6. **Reproducir y comunicar.** Implementar lectura y pruebas en Python con pandas, openpyxl, NumPy y SciPy. Usar statsmodels para los modelos y Matplotlib para figuras. Fijar versiones y semilla. Ejecutar de nuevo desde los Excel, comparar salidas y preparar en manuscript métodos, resultados y limitaciones.

## 5. Criterio para decidir qué volver a ensayar

Presentar juntos rendimiento inicial, bulbos documentados con dientes por 100 sembrados, variación entre los cuatro bloques y calidad observada. Identificar candidatos que mantengan su desempeño al cambiar el conteo de referencia. Si los indicadores discrepan, describir la disyuntiva y proponer validación en otra campaña. No declarar un ganador por el máximo observado ni construir un índice con ponderaciones posteriores a los resultados.
