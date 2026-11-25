# Calendario @tcg.rd

Hora local de Santo Domingo. Lanzamiento con 2 posts juntos el miércoles 18 para que el perfil no esté vacío
(el botón "Nosotros" del sitio lleva al Instagram). Después, unos 3 posts por semana.

**Desde el 2026-11-24, lo nuevo sale como reel.** Con 0 seguidores, los carruseles tuvieron 0 vistas y el reel 11.
Reel: 1080x1920, 15 a 20 s, una slide cada ~2.6 s con transición de deslizar y zoom, sin audio (Alejandro agrega una
canción en tendencia desde la app). Se hace con `carousels/bin/make_reel.py` (Pillow + ffmpeg, gratis). Caption corto:
2 a 3 líneas, 5 hashtags y "Link en la bio". No se reutilizan los posts ya publicados.

**Un tema = un post.** Antes de planear un post, revisar que su tema no esté ya publicado (en ningún formato).

Estrategia (adoptada el 2026-11-24):
- Hook con pregunta en el primer segundo (portada y primer frame).
- 3 a 4 reels por semana.
- Primero, reels para vendedores (el mercado tiene pocas cartas). El siguiente: "Sube tus cartas en 1 minuto".
- Videos reales de Alejandro con sus propias cartas, marcados con `carousels/bin/brand_clip.py` (logo, hook y
  "Link en la bio"). Solo clips que él grabe para esto; nunca sus fotos.

En vivo el 2026-11-24 (tcgm-beige.vercel.app/collection/pokemon): siguen solo Ethan's Magcargo RD$550 y Meowth RD$1,200.
Cualquier otra carta o precio en un post va marcado "Ejemplo".

| Fecha | Hora | Post (slug) | Pilar | Estado | Notas |
|---|---|---|---|---|---|
| mié 2026-11-18 | 6:00 p.m. | quienes-somos | confianza | Publicada | Publicar 1.º. Re-render 18 nov: Slakoth cambiada por Ethan's Magcargo RD$550 (en vivo, imagen oficial). Chat de Meowth RD$1,200 con el texto real del sitio. Caption A/B en `content/captions/quienes-somos.md`. |
| mié 2026-11-18 | 6:05 p.m. | como-vender | cómo funciona (vender) | Publicada | Publicar 2.º (queda arriba a la izquierda). Re-render 18 nov: portada Magcargo RD$550, paso 1 Meowth RD$1,200 (en vivo). Pasos 2 y 3: oferta de RD$500, marcados "Ejemplo". Caption A/B en `content/captions/como-vender.md`. |
| jue 2026-11-19 | 9:00 a.m. | precios-en-pesos | precios en RD$ | Publicada | Re-render con Magcargo RD$550 y Meowth RD$1,200. Quitar las slides de USD: desde el 5 nov el sitio no muestra USD en páginas públicas y el vendedor escribe el precio en RD$. |
| mar 2026-11-24 | 6:00 p.m. | (sin post) | | Saltado | como-comprar ya estaba publicado; Alejandro decidió no publicar nada hoy. |
| (antes) | | como-comprar | cómo funciona (comprar) | Publicada; el reel no se publica | Alejandro avisó el 24 que el tema ya está publicado: el reel de `carousels/delivery/como-comprar/` NO se publica (un tema = un post). Mimikyu, Psyduck e Iono's Wattrel no salieron en ningún post, así que siguen libres. Contenido del reel: vista del comprador, Mercado, oferta, "Reservada" en su panel (Por recibir), WhatsApp con el vendedor. Cartas nuevas sin repetir (Team Rocket's Mimikyu, Psyduck, Iono's Wattrel), precios de ejemplo marcados (no están en vivo). Reel 16 s, portada y caption B en `carousels/delivery/como-comprar/` (`como-comprar.mp4`, `como-comprar-cover.jpg`, `caption.txt`). |
| en espera | | primeros-100 | novedades | Bloqueada | Esperando que Alejandro confirme que la promo de 100 usuarios es real. Además, desde el 10 nov cada usuario tiene un máximo de 50 cartas (`20261110_card_limit.sql`), así que "sin límite" no es cierto hoy salvo que esos usuarios tengan un límite propio en `card_limits`. Pikachu, Gengar, Eevee y Jigglypuff no están en vivo. |
| por fechar | | ponle-precio | tips para coleccionistas | Idea | Cómo ponerle precio a tu carta: la referencia en RD$, el precio más bajo actual en Tcg.rd y la calculadora USD a RD$ del paso de precio (existe; solo sale si Tcg.rd encuentra la referencia de la carta). Como reel. |
| mié 2026-11-25 | 12:00 p.m. | ofertas-y-resenas | confianza | Idea | Cómo funcionan las ofertas y las reseñas entre coleccionistas. Sin reseñas inventadas. |
| jue 2026-11-26 | 9:00 a.m. | carta-de-la-semana | cartas del mercado | Esperando cartas (reel) | Una carta en vivo con su precio real. Alejandro publica 2 o 3 cartas reales de su colección el 24; el miércoles 25 revisar el sitio y usar una (imagen oficial de la API, nunca su foto). Hook con pregunta. |
| sáb 2026-11-28 | 11:00 a.m. | sube-tus-cartas | cómo funciona (vender) | Revisar: puede ser el mismo tema que como-vender | Para vendedores: "Sube tus cartas en 1 minuto". Antes, cronometrar la subida real en el sitio: si tarda más de un minuto, cambiar el título. Sin el paso "Identificar". Hook con pregunta. |
| por fechar | | (por definir) | novedades | Idea | Sale de `/instagram-plan-tcgrd trends` (colección o lanzamiento de Pokémon TCG de esas semanas). |
| por fechar | | en-tcgrd-hoy | cartas del mercado | Idea | Cartas reales publicadas ese día, con su precio del sitio. Hoy serían Ethan's Magcargo RD$550 y Meowth RD$1,200, que ya salen en los otros posts: mejor esperar a que haya cartas nuevas. |

Antes de cada post: el link de la bio apunta a https://tcgrd.yap.net.do/ (sin confirmar), y las cartas que salen siguen
en vivo o marcadas "Ejemplo".

Stories (opcional): el día de cada post, compartir el post en Story. El día del lanzamiento, una Story
con el link al sitio (sticker de enlace).

## Aprendizajes

- 2026-11-24: con 0 seguidores, los carruseles tuvieron 0 vistas y el reel 11. Lo nuevo sale como reel.

(el resto, cuando haya al menos 3 posts por pilar)
