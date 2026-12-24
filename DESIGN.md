# Diseño

**Idea:** papel claro, negro y naranja, con el afiche de la película principal delante de un disco naranja. Sigue la primera referencia que eligió zandro (barbería HAUS): fondo claro, titulares negros gruesos con una parte en cursiva naranja, botones negros con flecha en un cuadro naranja y una sección negra. Sin verdes en la interfaz.

- **Se edita en** `script/plantilla.html`. `index.html` se genera y se sobrescribe.
- **Color:** fondo `#fbf8f5`, superficies `#fff` y `#f4ebe4`, texto `#14100e` y `#62544c`. `--vivo #ff4d14` solo para discos, iconos y titulares grandes; `--luz #c03600` para texto pequeño naranja; `--fuego #d93c02` para rellenos con texto blanco; `--ambar #9a3800` para avisos; `--negro #120e0c` para tarjetas de película, función elegida, cines y pie, que redefinen los demás colores dentro. Solo tema claro.
- **Letra:** Archivo ancha 820 en mayúsculas para títulos, con la parte clave en cursiva naranja (`<em>`; en las películas, lo que va tras los dos puntos). Onest para lo demás. Están en `script/fuentes/` (licencia OFL) y `generar.py` las incrusta.
- **Estructura:** Películas, Cines y Estrenos. La portada va en este orden: película en más cines, días y todas las películas, cifras del día, atajos a cines (por zona en Lima, por ciudad en todo el Perú) y próximos estrenos. Cada película y cada cine tienen su enlace: `#pelicula/nombre/día/ciudad` y `#cine/nombre/día`; `#estrenos/nombre` baja hasta ese estreno. En celular la navegación va abajo.
- **Movimiento:** el disco amanece detrás del afiche, el afiche se inclina hacia el cursor, las flechas giran y al abrir una película su afiche viaja a su página. Se apaga con "reducir movimiento".
- **Profundidad al bajar:** disco, afiches, letrero, cinta de títulos, fotos y titulares se mueven a distinta velocidad con `animation-timeline` (CSS, sin JavaScript). Nunca cambia la velocidad del scroll ni oculta contenido. Sin soporte del navegador o con "reducir movimiento", queda quieto.
- **Fotos propias:** `imagenes/` (ver su `LEEME.md`). `generar.py` pasa a la página solo las que existen.
- **Película en celular:** la ciudad va en su fila; al bajar quedan título, zona y días. Los cines se pliegan por zona (o por ciudad en "Todo el Perú") y se recuerda la última zona abierta. Con menos de 7 cines, o al buscar un cine, se muestran todos.
- **Cines:** arriba, buscador y una marquesina (dibujada en CSS) con las películas y funciones del día; en celular se quita. Zona y cadena se eligen con botones. Cada tarjeta dice cuántas películas da el cine, la próxima función y muestra hasta tres afiches. "Tus cines" (con estrella) van primero, en negro.
- **Estrenos:** arriba, el próximo estreno con una hoja de calendario. Los meses quedan fijos al bajar y marcan en cuál estás; cada afiche lleva su día. En celular, afiche a la izquierda y datos a la derecha.
- **Tu zona:** en una ciudad con varias zonas, la película pregunta "¿Por dónde estás?" una vez y lo recuerda. La zona es el título, igual que la ciudad en la portada; las demás quedan plegadas. Se puede ver por cine o por hora.
- **Función elegida:** las horas se tocan y abren un resumen negro (al lado en escritorio, desde abajo en celular). Es la única pieza negra entre los horarios. Queda en el enlace: `#pelicula/nombre/día/ciudad/función`. No se venden entradas y el resumen lo dice.
- **Salas:** idioma y 2D o 3D primero; la sala especial aparte, explicada en `SALAS` (plantilla). Si no hay explicación comprobada, se muestra solo el nombre.
- **Sin resultados:** se dice qué filtro estorba y se ofrece quitarlo.
- **Sin afiche:** se muestra un afiche con el título, nunca una caja gris ni una frase que diga que no existe.
- **Zonas de Lima:** se deducen del nombre y la dirección (`ZONAS` en la plantilla). Un cine sin coincidencia cae en "Otras zonas".
