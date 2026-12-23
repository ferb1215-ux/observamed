# Prompts para ChatGPT: imágenes de la sentencia del Consejo de Estado

Serie exclusiva de la sentencia (color propio, distinto al de los boletines): vino tinto `#8B1E3F`, vino oscuro `#4A0E22`, dorado `#F4BC3F`, fondo crema `#FBF1F4`.
Pegar primero el bloque "Estilo de la serie" y después, uno por uno, los prompts de cada imagen. Revisar siempre que el texto en la imagen esté bien escrito (los generadores se equivocan con tildes y números); si sale mal, pedir "corrige solo el texto, deja el diseño igual".

---

## Estilo de la serie (pegar una vez al inicio de la conversación)

```
Vas a crear una serie de imágenes informativas sobre una sentencia judicial colombiana de precios de medicamentos, para el sitio web y el Instagram de un observatorio de medicamentos.

Estilo para TODAS las imágenes de la serie:
- Ilustración editorial plana, limpia y seria, tipo infografía de periódico; nada de fotografía.
- Paleta fija: vino tinto #8B1E3F, vino oscuro #4A0E22, dorado #F4BC3F para resaltar, fondo crema #FBF1F4 y texto casi negro #1F2937.
- Tipografía sans serif gruesa para los títulos; poco texto, grande y legible en celular.
- Íconos simples: balanza de la justicia, documentos, cajas de medicamentos, gráficos, personas genéricas sin rostro.
- Prohibido: personas reales, caras reconocibles, logos o escudos de entidades (Consejo de Estado, ministerios, superintendencias, INVIMA), marcas comerciales de medicamentos, banderas y sellos oficiales.
- Todo el texto en español, exactamente como te lo doy, con tildes.
- Formato vertical 1080 x 1350 salvo que te pida otro.
- En la esquina inferior, en letra pequeña: "Fuente: Consejo de Estado, sentencia del 17 sep 2026" y la página que te indique.
Confirma que entendiste y espera el primer encargo.
```

---

## 1. Qué cambió la segunda instancia

```
Imagen 1 de la serie. Tres tarjetas verticales una al lado de la otra, cada una con un sello de color y un ícono:
- Sello "CONFIRMA" (verde oscuro), ícono de visto bueno: "Se mantiene el fallo de 2024"
- Sello "MODIFICA" (vino tinto), ícono de lápiz sobre documento: "La nueva política puede ser un CONPES u otro instrumento"
- Sello "ADICIONA" (dorado), ícono de lupa sobre lista: "Nuevo comité que vigila el cumplimiento"
Título arriba: "Lo que decidió el Consejo de Estado". Fuente: pp. 71-73.
```

## 2. La línea del tiempo del caso

```
Imagen 2 de la serie. Línea de tiempo horizontal con 4 hitos (círculos sobre una línea vino tinto; el último en dorado):
- "2019 · La Procuraduría presenta la demanda"
- "2021 · Pierde vigencia la política farmacéutica de 2012"
- "12 dic 2024 · Primera sentencia (Tribunal de Cundinamarca)"
- "17 sep 2026 · Sentencia del Consejo de Estado"
Título: "Así llegamos a esta sentencia". Fuente: pp. 10, 12, 45, 73.
```

## 3. La mesa de trabajo

```
Imagen 3 de la serie. Vista desde arriba de una mesa redonda con sillas y pequeños íconos genéricos alrededor (ministerio, laboratorio, droguería, hospital, pacientes, academia, control). En el centro de la mesa un documento con el texto "Nueva política farmacéutica nacional".
Título: "La sentencia ordena sentarse a construir una nueva política". Subtítulo pequeño: "La dirigen MinSalud, la Comisión de Precios y el INVIMA". Fuente: pp. 71-72.
```

## 4. Los nueve temas de la mesa

```
Imagen 4 de la serie. Lista numerada en romanos (i a ix) dentro de círculos vino tinto, texto corto al lado de cada uno:
i. Control de precios
ii. Genéricos y compras públicas
iii. Datos de precios públicos (SISMED)  ← resaltar esta fila con fondo dorado claro
iv. Facturación electrónica
v. Desabastecimiento
vi. Producción nacional
vii. Patentes
viii. Financiación del sistema
ix. Cronograma
Título: "9 temas que debe estudiar la mesa". Fuente: pp. 71-72.
```

## 5. SISMED: precios públicos

```
Imagen 5 de la serie. Una base de datos (cilindro) con cajas de medicamentos genéricas; de ella salen flechas hacia una pantalla de celular abierta al público que muestra una tabla de precios sin marcas.
Tres palabras grandes en dorado: "Público · Revisable · Dinámico".
Título: "Un sistema de precios que todos puedan consultar". Texto pequeño: "Punto iii de la mesa de trabajo". Fuente: pp. 13, 72.
```

## 6. El comité de verificación

```
Imagen 6 de la serie. Un tablero tipo lista de chequeo con casillas, una balanza pequeña y un reloj; alrededor, cuatro íconos genéricos rotulados: "Magistrado del Tribunal (preside)", "Procuraduría", "Entidades demandadas", "Ministerio Público".
Título: "¿Quién vigila que se cumpla?". Fuente: p. 73.
```

## 7. Los tres problemas probados

```
Imagen 7 de la serie. Tres íconos grandes en fila, cada uno con su rótulo:
- Etiqueta de precio con signo de alerta: "Fallas en la política de precios"
- Lupa: "Vigilancia y control insuficientes"
- Estante de farmacia casi vacío: "Desabastecimiento de medicamentos"
Título: "Los tres problemas que encontró la justicia". Fuente: p. 15.
```

## 8. Lo que dijo la demanda (con aviso)

```
Imagen 8 de la serie. Una caja de medicamentos grande dividida: una franja muy delgada dorada rotulada "2,5 %" y el resto vino tinto claro.
Título: "Según la demanda, solo el 2,5 % de los medicamentos tendría precio máximo". Debajo, en una franja visible: "Afirmación de la Procuraduría en su demanda; la sentencia no la da por probada". Fuente: pp. 4-5.
```

---

## Formatos adicionales

- Portada de la sección web (horizontal): pedir "la misma imagen 1 en formato horizontal 1600 x 900, con más aire a los lados".
- Historia de Instagram: pedir "versión 1080 x 1920 de la imagen N, con el título más arriba y espacio libre abajo para stickers".

## Antes de publicar

1. Revisar ortografía, tildes y cifras contra `sentencia.json`.
2. Confirmar que no aparecen logos, escudos, marcas comerciales ni personas reconocibles.
3. Guardar en `prototipo/img/sentencia/` con nombre `sentencia-<n>-<tema>.png` y avisar para insertarlas en la página.
