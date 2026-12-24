// Se ejecuta en una pestaña abierta en https://www.cineplanet.com.pe/peliculas.
// Devuelve el mismo JSON que cineplanet() en extraer.py. Guardarlo con importar_cineplanet.py.
const leer = async p => (await fetch('/api/v1-web/cache/' + p)).json();
const [C, M, S] = [await leer('cinemascache'), await leer('moviescache'), await leer('sessioncache')];
const ses = Object.fromEntries(S.sessions.map(s => [s.id, s]));
const ids = new Set(C.cinemas.map(c => c.ID));
JSON.stringify({
  capturado: new Date().toISOString(),
  cines: C.cinemas.map(c => ({id: c.ID, nombre: c.name, direccion: c.address, distrito: c.secondAddress, ciudad: c.city})),
  peliculas: M.movies.map(m => ({
    titulo: m.title, estreno: (m.OpeningDate || '').slice(0, 10), proximamente: m.isComingSoon, preventa: m.isPreSale,
    genero: m.genre, clasif: m.ratingDescription, min: m.runTime, sinopsis: m.synopsis,
    img: m.posterUrl ? m.posterUrl + '&width=379' : null,
    funciones: m.cinemas.filter(c => ids.has(c.cinemaId)).flatMap(c => c.dates.flatMap(d => d.sessions.filter(i => ses[i])
      .map(i => [c.cinemaId, ses[i].showtime.slice(0, 16), ses[i].languages.join('/'), ses[i].formats.join('+')])))
  }))
}).padEnd(130000, ' ')
