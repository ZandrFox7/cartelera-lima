# Cartelera de cines del Perú

Películas en cartelera, horarios y próximos estrenos de los cines del Perú: Cineplanet, Cinemark, Cinépolis, Cinestar, Movie Time y Cinerama.

- `index.html`: la página con filtros por ciudad, día, película, cadena, cine, idioma y hora. Es estática, no necesita servidor.
- `cartelera-peru.xlsx`: los mismos datos en Excel.
- `script/`: vuelve a obtener los datos y genera ambos archivos.

## Actualizar los datos

```
pip install -r requirements.txt
python script/extraer.py
python script/generar.py
```

`extraer.py` avisa qué cadenas respondieron. Si una cadena falla, se conservan sus horarios anteriores que sigan vigentes y la página avisa de su fecha.

## Páginas para Google

`script/paginas.py` escribe, cada vez que se generan los datos, una página propia por película, cine y ciudad, más `cines/`, `estrenos/` y `sitemap.xml`. La página principal cambia de vista con `#` y Google la cuenta como una sola; estas tienen dirección, título y descripción propios y llevan a la principal para elegir la función. No se editan a mano: el texto está en `script/paginas.py` y el estilo en `paginas/estilo.css`.

Una película que sale de cartelera conserva su dirección 90 días con un aviso (`script/datos/pasadas.json`), para no romper enlaces compartidos. La imagen que sale al compartir es `marca/compartir.png`; en las páginas de película, su afiche.

## Afiches

Los afiches se cargan desde las webs de los cines; no se guardan copias aquí. Si una cadena los retira o bloquea, se prueba con otra y, si no hay, sale "Sin afiche".

## Imágenes propias

Las fotos de la página van en `imagenes/`; su `LEEME.md` dice qué nombre y tamaño usa cada espacio.

## Actualización automática

`.github/workflows/actualizar.yml` lee los cines cada día hacia las 7:17 y las 13:17 (hora de Lima) y publica el resultado. También se puede lanzar a mano en la pestaña Actions, con "Run workflow".

## Límites conocidos

- Cineplanet rechaza (403) la lectura desde GitHub. Se lee aparte desde un navegador con `script/cineplanet_navegador.js` y se guarda con `script/importar_cineplanet.py`. Si ese día no se lee, la página avisa de qué fecha son sus horarios.
- UVK no está incluido: su web no cargó.
- Cinerama solo publica los horarios del día en curso.
- Los horarios son de cada cadena y pueden cambiar.

## En toca.pe

La página también se publica en https://toca.pe/cartelera/. El repositorio `tocape-pe/toca-pe` copia desde aquí `index.html`, `marca/`, `sitemap.xml`, las páginas para Google y las fotos de `imagenes/` cada 15 minutos (su acción "Sincronizar cartelera"). Los cambios se hacen aquí, nunca en `web/cartelera`.
