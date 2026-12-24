# Diseño

**Idea:** negro cálido y naranja encendido, con la película principal delante de un disco de luz: el proyector. Sigue tres referencias que eligió zandro (negro con naranja o rojo, titulares gruesos con una parte en cursiva, tarjetas redondeadas, botones con flecha). Sin verdes en la interfaz.

- **Se edita en** `script/plantilla.html`. `index.html` se genera y se sobrescribe.
- **Color:** fondo `#0b0908`, superficies `#181210` y `#2a1d18`, texto `#fbf7f4` y `#c0b1a8`. `--fuego #d93c02` para rellenos con texto blanco; `--luz #ff5f29` para texto y trazos sobre negro; `--ambar #ffb08a` para avisos; `--papel #f8f1eb` solo para la función elegida. Solo tema oscuro. El afiche aporta formas al resplandor, nunca su color.
- **Letra:** Archivo ancha 820 en mayúsculas para títulos, con la parte clave en cursiva naranja (`<em>`; en las películas, lo que va tras los dos puntos). Onest para lo demás. Están en `script/fuentes/` (licencia OFL) y `generar.py` las incrusta.
- **Estructura:** Películas, Cines y Estrenos. Cada película y cada cine tienen su enlace: `#pelicula/nombre/día/ciudad` y `#cine/nombre/día`. En celular la navegación va abajo.
- **Movimiento:** el disco amanece detrás del afiche, el afiche se inclina hacia el cursor, las flechas giran y al abrir una película su afiche viaja a su página. Se apaga con "reducir movimiento".
- **Película en celular:** la ciudad va en su fila; al bajar quedan título, zona y días. Los cines se pliegan por zona (o por ciudad en "Todo el Perú") y se recuerda la última zona abierta. Con menos de 7 cines, o al buscar un cine, se muestran todos.
- **Tu zona:** en una ciudad con varias zonas, la película pregunta "¿Por dónde estás?" una vez y lo recuerda. La zona es el título, igual que la ciudad en la portada; las demás quedan plegadas. Se puede ver por cine o por hora.
- **Función elegida:** las horas se tocan y encienden un resumen color papel (al lado en escritorio, desde abajo en celular). Es lo único claro de la sala. Queda en el enlace: `#pelicula/nombre/día/ciudad/función`. No se venden entradas y el resumen lo dice.
- **Salas:** idioma y 2D o 3D primero; la sala especial aparte, explicada en `SALAS` (plantilla). Si no hay explicación comprobada, se muestra solo el nombre.
- **Sin resultados:** se dice qué filtro estorba y se ofrece quitarlo.
- **Sin afiche:** se muestra un afiche con el título, nunca una caja gris ni una frase que diga que no existe.
- **Zonas de Lima:** se deducen del nombre y la dirección (`ZONAS` en la plantilla). Un cine sin coincidencia cae en "Otras zonas".
