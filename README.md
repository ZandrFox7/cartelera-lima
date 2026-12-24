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

## Afiches

Los afiches se cargan desde las webs de los cines; no se guardan copias aquí. Si una cadena los retira o bloquea, se prueba con otra y, si no hay, sale "Sin afiche".

## Actualización automática

`.github/workflows/actualizar.yml` lee los cines cada día hacia las 7:17 y las 13:17 (hora de Lima) y publica el resultado. También se puede lanzar a mano en la pestaña Actions, con "Run workflow".

## Límites conocidos

- Cineplanet rechaza (403) la lectura desde GitHub. Sus horarios se leyeron desde un navegador y no se actualizan con la tarea diaria; la página muestra de qué fecha son.
- UVK no está incluido: su web no cargó.
- Cinerama solo publica los horarios del día en curso.
- Los horarios son de cada cadena y pueden cambiar.
