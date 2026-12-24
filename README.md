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

`extraer.py` avisa qué cadenas respondieron. Si una web rechaza la conexión, esa cadena queda fuera y la página lo indica. No sigas si falla una cadena que te importa: `generar.py` reemplaza la página anterior.

## Afiches

Los afiches se cargan desde las webs de los cines; no se guardan copias aquí. Si una cadena los retira o bloquea, se prueba con otra y, si no hay, sale "Sin afiche".

## Límites conocidos

- La página no se actualiza sola.
- Cineplanet rechazó (403) la descarga de películas desde un servidor en la nube. Los datos incluidos se leyeron desde un navegador.
- UVK no está incluido: su web no cargó.
- Cinerama solo publica los horarios del día en curso.
- Los horarios son de cada cadena y pueden cambiar.
