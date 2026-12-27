# Pósters de terror para Nuvio

34 portadas verticales (1000 × 1500) y los archivos para armar un tablero de terror en Nuvio con AIOMetadata. Ilustraciones originales; no están afiliadas a los servicios ni festivales que nombran.

![Vista previa](vista-previa.jpg)

## Instalar todo

Antes de empezar, exporta tu configuración de AIOMetadata y tus colecciones de Nuvio, como respaldo.

1. **AIOMetadata:** en **Catalogs**, toca **Import Setup** y usa este archivo. Elige agregar (merge), no reemplazar, y guarda.

   `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/1-aiometadata-catalogos.json`

2. **Nuvio:** actualiza o reinstala el addon AIOMetadata para que cargue los catálogos nuevos.
3. **Nuvio:** en **Collections → Import**, usa este otro archivo.

   `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/2-nuvio-carpetas.json`

Las carpetas buscan el addon con el identificador `aio-metadata`. Streaming usa la disponibilidad de Estados Unidos.

La fila de festivales tiene pósters pero no carpetas: TMDB no permite filtrar por festival, así que necesita listas aparte.

## Novedades

| Póster | Enlace |
| --- | --- |
| Películas | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/novedades/peliculas.jpg` |
| Series | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/novedades/series.jpg` |

## Streaming

| Póster | Enlace |
| --- | --- |
| SHUDDER | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/streaming/shudder.jpg` |
| NETFLIX | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/streaming/netflix.jpg` |
| PRIME VIDEO | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/streaming/prime-video.jpg` |
| HBO MAX | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/streaming/hbo-max.jpg` |
| HULU | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/streaming/hulu.jpg` |
| PEACOCK | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/streaming/peacock.jpg` |
| PARAMOUNT+ | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/streaming/paramount.jpg` |
| APPLE TV | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/streaming/apple-tv.jpg` |

## Géneros

| Póster | Enlace |
| --- | --- |
| Slasher | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/slasher.jpg` |
| Sobrenatural | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/sobrenatural.jpg` |
| Zombis | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/zombis.jpg` |
| Vampiros | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/vampiros.jpg` |
| Casas embrujadas | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/casas-embrujadas.jpg` |
| Posesión | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/posesion.jpg` |
| Brujas | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/brujas.jpg` |
| Hombres lobo | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/hombres-lobo.jpg` |
| Criaturas | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/criaturas.jpg` |
| Psicológico | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/psicologico.jpg` |
| Found footage | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/found-footage.jpg` |
| Terror folk | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/terror-folk.jpg` |
| Terror espacial | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/generos/terror-espacial.jpg` |

## Festivales

| Póster | Enlace |
| --- | --- |
| Sitges | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/festivales/sitges.jpg` |
| Fantastic Fest | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/festivales/fantastic-fest.jpg` |
| Fantasia | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/festivales/fantasia.jpg` |
| FrightFest | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/festivales/frightfest.jpg` |
| Mórbido | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/festivales/morbido.jpg` |

## Continentes

| Póster | Enlace |
| --- | --- |
| Norteamérica | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/continentes/norteamerica.jpg` |
| Latinoamérica | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/continentes/latinoamerica.jpg` |
| Europa | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/continentes/europa.jpg` |
| Asia | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/continentes/asia.jpg` |
| África | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/continentes/africa.jpg` |
| Oceanía | `https://raw.githubusercontent.com/auwboyz/nuvio-posster/main/continentes/oceania.jpg` |

## Cambiar los diseños

`fuente/build.py` dibuja todo. Necesita Python con OpenCV, NumPy y Pillow, `rsvg-convert` y la tipografía Anton.

```
python3 fuente/build.py salida          # todos
python3 fuente/build.py salida vampiros # uno
python3 fuente/catalogos.py .           # los dos archivos JSON
```
