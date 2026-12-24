# Diseño

**Idea:** una sala de cine a oscuras. La única luz viene de la pantalla: el afiche que miras tiñe la página.

- **Se edita en** `script/plantilla.html`. `index.html` se genera y se sobrescribe.
- **Color:** sala `#07161a`, superficies `#0f272d` y `#183a42`, texto `#f3f1ea` y `#a9c1c6`, luz de proyector `#ffe0b0` (lo elegido y los enlaces), ámbar `#ff9147` (próxima función y avisos). Solo tema oscuro.
- **Letra:** Anybody ancha 800 para títulos, Onest para lo demás. Están en `script/fuentes/` (licencia OFL) y `generar.py` las incrusta.
- **Estructura:** Películas, Cines y Estrenos. Cada película y cada cine tienen su enlace: `#pelicula/nombre/día/ciudad` y `#cine/nombre/día`. En celular la navegación va abajo.
- **Movimiento:** el afiche se inclina hacia el cursor, los demás se atenúan y al abrirlo viaja a su página. Se apaga con "reducir movimiento".
- **Película en celular:** la ciudad va en su fila; al bajar quedan título, zona y días. Los cines se pliegan por zona (o por ciudad en "Todo el Perú") y se recuerda la última zona abierta. Con menos de 7 cines, o al buscar un cine, se muestran todos.
- **Tu zona:** en una ciudad con varias zonas, la película pregunta "¿Por dónde estás?" una vez y lo recuerda. La zona es el título, igual que la ciudad en la portada; las demás quedan plegadas. Se puede ver por cine o por hora.
- **Función elegida:** las horas se tocan y encienden un resumen color luz (al lado en escritorio, desde abajo en celular). Es lo único claro de la sala. Queda en el enlace: `#pelicula/nombre/día/ciudad/función`. No se venden entradas y el resumen lo dice.
- **Salas:** idioma y 2D o 3D primero; la sala especial aparte, explicada en `SALAS` (plantilla). Si no hay explicación comprobada, se muestra solo el nombre.
- **Sin resultados:** se dice qué filtro estorba y se ofrece quitarlo.
- **Sin afiche:** se muestra un afiche con el título, nunca una caja gris ni una frase que diga que no existe.
- **Zonas de Lima:** se deducen del nombre y la dirección (`ZONAS` en la plantilla). Un cine sin coincidencia cae en "Otras zonas".
