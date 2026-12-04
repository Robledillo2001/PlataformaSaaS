# Parte A. Análisis geoespacial de la finca

## 1. Objetivo

El objetivo de esta parte de la prueba es analizar la finca «Los Pinarejos», situada en Villalba de la Sierra (Cuenca), mediante su geometría y los datos públicos del Catastro.

Se han realizado las siguientes operaciones:

- Calcular la superficie de la finca en hectáreas.
- Consultar las parcelas catastrales que intersectan con la finca.
- Calcular la superficie de cada parcela que queda dentro de la finca.
- Obtener los porcentajes de ocupación.
- Comprobar otras dos parcelas catastrales de Lugo y Tenerife.
- Validar una geometría dudosa y determinar si debe aceptarse.

## 2. Tecnologías utilizadas

- **Python:** lenguaje utilizado para desarrollar el procesamiento geoespacial.
- **Shapely:** creación, validación y análisis de geometrías, incluyendo cálculos de superficies e intersecciones.
- **PyProj:** transformación entre sistemas de referencia de coordenadas (CRS).
- **Requests:** realización de peticiones HTTP al servicio WFS del Catastro.
- **XML ElementTree:** lectura y extracción de información de las respuestas XML.
- **JSON:** almacenamiento de los resultados del procesamiento.

## 3. Cálculo de la superficie de la finca

La geometría original de la finca se proporciona en el sistema de referencia EPSG:23030 (ED50 / UTM huso 30).

Para realizar los cálculos y consultar correctamente los datos catastrales, se ha transformado la geometría al sistema EPSG:25830 (ETRS89 / UTM huso 30).

Se ha utilizado PyProj para realizar la transformación y Shapely para calcular la superficie.

| Concepto | Resultado |
|---|---:|
| Superficie original | 136.000,00 m² |
| Superficie transformada | 135.999,51 m² |
| Superficie transformada en hectáreas | 13,59995 ha |

La superficie final utilizada para los cálculos es de aproximadamente **13,60 hectáreas**.

Se utiliza la geometría transformada porque las coordenadas proyectadas en UTM permiten calcular superficies en metros cuadrados.

## 4. Consulta de parcelas catastrales

Para obtener las parcelas se ha utilizado el servicio WFS de la Sede Electrónica del Catastro.

La consulta se realiza mediante una caja envolvente (BBOX) calculada a partir de la geometría de la finca transformada al sistema EPSG:4258.

El servicio devuelve las parcelas candidatas que se encuentran dentro de esa zona de consulta. Sin embargo, no todas tienen por qué intersectar realmente con la finca.

Por este motivo, se ha calculado la intersección geométrica entre cada parcela y el polígono exacto de la finca utilizando Shapely.

**Resultados de la consulta:**

| Concepto | Resultado |
|---|---:|
| Parcelas encontradas | 19 |
| Parcelas que intersectan con la finca | 14 |
| Parcelas que no intersectan | 5 |

## 5. Superficie de las parcelas dentro de la finca

Para cada parcela intersectada se ha calculado la superficie de la geometría resultante de la intersección.

También se han calculado los siguientes porcentajes:

- **Hectáreas dentro:** superficie de la intersección dividida entre 10.000.
- **Porcentaje de finca:** superficie de la intersección dividida entre la superficie total de la finca y multiplicada por 100.
- **Porcentaje de parcela:** superficie de la intersección dividida entre la superficie total de la parcela y multiplicada por 100.

Los resultados son:

| Referencia catastral | Hectáreas dentro | % de finca | % de parcela |
|---|---:|---:|---:|
| 16255A50900025 | 0,3671 | 2,6989 % | 13,5138 % |
| 16255A50900026 | 1,0908 | 8,0207 % | 52,0613 % |
| 16255A50900027 | 1,9430 | 14,2866 % | 39,6586 % |
| 16255A50900041 | 2,7674 | 20,3485 % | 56,3075 % |
| 16255A50900042 | 0,6885 | 5,0628 % | 100,0000 % |
| 16255A50900043 | 1,3144 | 9,6651 % | 100,0000 % |
| 16255A50900048 | 1,4594 | 10,7312 % | 99,6680 % |
| 16255A50900049 | 1,3256 | 9,7475 % | 92,1037 % |
| 16255A50900050 | 0,5918 | 4,3511 % | 36,1707 % |
| 16255A50900051 | 0,0208 | 0,1532 % | 1,0223 % |
| 16255A50909011 | 1,6939 | 12,4552 % | 17,3574 % |
| 16255A50909015 | 0,3021 | 2,2212 % | 11,3266 % |
| 16255A51000079 | 0,0187 | 0,1376 % | 1,8081 % |
| 16255A51000080 | 0,0164 | 0,1203 % | 0,7908 % |

La suma de las superficies de intersección, utilizando los valores sin redondear, es aproximadamente **135.999,51 m²**, equivalente a la superficie total de la finca.

## 6. Comprobación de cobertura y solapamientos

Para comprobar que las parcelas cubren correctamente la finca, se ha utilizado la unión geométrica de todas las intersecciones.

A partir de esta unión se han calculado:

- La superficie cubierta.
- La superficie que queda sin cubrir.
- La superficie solapada entre parcelas.
- El porcentaje de cobertura de la finca.

| Concepto | Resultado |
|---|---:|
| Superficie de la finca | 135.999,51 m² |
| Superficie cubierta | 135.999,51 m² |
| Superficie sin cubrir | 0,00 m² |
| Superficie solapada | 0,00 m² |
| Porcentaje cubierto | 100 % |

La comprobación confirma que las parcelas intersectadas cubren el 100 % de la superficie de la finca, sin huecos ni solapamientos detectados en el análisis geométrico.

Las pequeñas diferencias de precisión que puedan aparecer en los decimales se deben al cálculo geométrico y al redondeo de los resultados.

## 7. Comprobación de otras parcelas catastrales

Se han consultado otras dos referencias catastrales para comparar la superficie calculada a partir de sus geometrías con la superficie declarada por Catastro mediante el atributo `cp:areaValue`.

### 7.1. Parcela de Lugo

- Referencia catastral: `27023A14100219`.
- Sistema de referencia utilizado: EPSG:25829.
- Superficie calculada geométricamente: 18.412,72 m².
- Superficie declarada por Catastro: 18.409,00 m².
- Diferencia: +3,72 m².
- Diferencia porcentual aproximada: +0,0202 %.

### 7.2. Parcela de Tenerife

- Referencia catastral: `38043A01700438`.
- Sistema de referencia utilizado: EPSG:25828.
- Superficie calculada geométricamente: 1.944.105,31 m².
- Superficie declarada por Catastro: 1.944.084,00 m².
- Diferencia: +21,31 m².
- Diferencia porcentual aproximada: +0,0011 %.

### 7.3. Explicación de las diferencias

En ambos casos, la superficie calculada a partir de la geometría es ligeramente superior a la declarada por Catastro.

Estas diferencias pueden deberse a la precisión de las coordenadas, al proceso de transformación entre sistemas de referencia y a los criterios utilizados para calcular o almacenar la superficie catastral.

Las diferencias son muy pequeñas en relación con la superficie total de cada parcela.

Se han conservado ambos valores para poder realizar la comparación, sin sustituir la superficie declarada por Catastro por la superficie calculada geométricamente.

## 8. Validación de la finca dudosa

Se ha analizado la geometría dudosa proporcionada en el enunciado:

`POLYGON ((578000 4456000, 578300 4456300, 578300 4456000, 578000 4456300, 578000 4456000))`

Para comprobar su validez se ha utilizado Shapely, mediante la propiedad `is_valid` y la función `explain_validity`.

El resultado obtenido ha sido:

- Geometría válida: `False`.
- Motivo: `Self-intersection[578150 4456150]`.

La geometría presenta una autointersección, ya que parte de su contorno se cruza consigo mismo.

**Decisión: finca rechazada.**

No se ha aplicado ninguna reparación automática a la geometría, siguiendo el criterio indicado en el enunciado. Una reparación podría modificar la geometría original y alterar su superficie.

## 9. Archivo de resultados generado

Los resultados del análisis se almacenan en el archivo `resultados.json`.

Este archivo contiene:

- La superficie de la finca en hectáreas.
- Las referencias catastrales de las parcelas intersectadas.
- Las hectáreas dentro de la finca.
- Los porcentajes de ocupación de la finca y de cada parcela.
- La comparación de las dos parcelas adicionales.
- El resultado de aceptación o rechazo de la finca dudosa, su motivo y la superficie correspondiente.

## 10. Conclusión

El análisis ha permitido calcular la superficie de la finca «Los Pinarejos» y localizar las parcelas catastrales que intersectan con ella.

Se han encontrado 19 parcelas en la consulta inicial, de las cuales 14 intersectan con la geometría de la finca. La unión de las intersecciones cubre el 100 % de su superficie, sin huecos ni solapamientos detectados.

También se han comprobado dos parcelas adicionales de distintas zonas de España, obteniendo diferencias reducidas entre las superficies geométricas y las declaradas por Catastro.

Por último, se ha detectado y rechazado correctamente una geometría no válida debido a una autointersección.

Con estas comprobaciones se da por completado el análisis geoespacial correspondiente a la Parte A de la prueba técnica.