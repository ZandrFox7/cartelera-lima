# Diseño

**Idea:** una sala de cine a oscuras. La única luz viene de la pantalla: el afiche que miras tiñe la página.

- **Se edita en** `script/plantilla.html`. `index.html` se genera y se sobrescribe.
- **Color:** sala `#07161a`, superficies `#0f272d` y `#183a42`, texto `#f3f1ea` y `#a9c1c6`, luz de proyector `#ffe0b0` (lo elegido y los enlaces), ámbar `#ff9147` (próxima función y avisos). Solo tema oscuro.
- **Letra:** Anybody ancha 800 para títulos, Onest para lo demás. Están en `script/fuentes/` (licencia OFL) y `generar.py` las incrusta.
- **Estructura:** Películas, Cines y Estrenos. Cada película y cada cine tienen su enlace: `#pelicula/nombre/día/ciudad` y `#cine/nombre/día`. En celular la navegación va abajo.
- **Movimiento:** el afiche se inclina hacia el cursor, los demás se atenúan y al abrirlo viaja a su página. Se apaga con "reducir movimiento".
- **Película en celular:** la ciudad va en su fila; al bajar quedan título, zona y días. Los cines se pliegan por zona (o por ciudad en "Todo el Perú") y se recuerda la última zona abierta. Con menos de 7 cines, o al buscar un cine, se muestran todos.
- **Horarios:** no parecen botones, porque la página no vende entradas.
- **Sin afiche:** se muestra un afiche con el título, nunca una caja gris.
- **Zonas de Lima:** se deducen del nombre y la dirección (`ZONAS` en la plantilla). Un cine sin coincidencia cae en "Otras zonas".
