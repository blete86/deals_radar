# PS Deals Radar España (PS5 & PS4 + PS Plus)

Aplicación web estilo gaming para consultar diariamente las mejores ofertas de juegos físicos y digitales en España (**Amazon.es, Carrefour, El Corte Inglés, MediaMarkt, PcComponentes y PS Store**), junto con los **Juegos del Mes (Essential)** y las novedades de **PS Plus Extra**.

## Estructura del proyecto

- `index.html`, `styles.css`, `app.js`: Interfaz moderna con estilo PlayStation, filtros por consola (PS5 / PS4), tienda, buscador, carátulas estilo caja PS5/PS4 y botón **Actualizar búsqueda**.
- `data/deals.json`: Base de datos de ofertas y catálogo PS Plus.
- `scripts/update_deals.py`: Script en Python ejecutado automáticamente cada día.
- `.github/workflows/update-deals.yml`: Automatización diaria con **GitHub Actions** (todos los días a las 08:00 UTC y ejecución manual con *workflow_dispatch*).

## Cómo publicarlo en GitHub Pages

1. Sube todos los archivos de este ZIP a un repositorio en GitHub (incluyendo la carpeta oculta `.github`).
2. Ve a **Settings -> Pages** en tu repositorio.
3. En **Source**, selecciona `Deploy from a branch`, elige la rama `main` y carpeta `/ (root)`, y guarda.
4. En **Settings -> Actions -> General**, activa **Read and write permissions** para que el workflow diario pueda actualizar `data/deals.json`.
