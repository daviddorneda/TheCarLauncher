# Referencia visual MMI (Audi MIB3, 2021)

Material extraido del simulador de PC del MIB3 (interfaz 35.12, textos 20210215, Clu35).
Es propiedad de Audi/VW. Solo sirve como referencia para recrear el tema MMI; no se
distribuye ni se incluye en la app (esta carpeta esta en `docs/`, fuera de `res/`).

- `tiles/`      ilustracion de cada funcion del menu principal (radio, media, phone, navi, car, setup...)
- `tiles-video/` version animada (webm) de cada ilustracion, para ver como se mueven
- `fonts/`      Audi Type (Display High Light y Normal, y variante arabe), la tipografia del MMI
- `tile-frame/` brillo superior de las teselas
- `sidebar/`    fondo de la barra lateral e iconos de los 5 atajos (normal y activo)

Medidas del menu principal (captura 1871x719): tesela 281 px de ancho con borde de 1 px #5E6464,
relleno negro a #0E1111, linea inferior de 2 px (naranja #FABB25 Radio/Media, verde #83B60A Phone,
cian #1099AD Navi, rojo #A50606 Car, blanco Favoritos/Ajustes/Ayuda). Barra lateral: 120 px, botones
#121212, seleccionado #272727 con borde derecho #A8A8A8.
