# Simulador MMI con backend falso (experimento)

Estado: **incompleto**. El menú, la barra lateral y las tarjetas de inicio funcionan sin backend.
Las pantallas interiores (Radio, Media, Teléfono, Navi, Ajustes) siguen en "se está inicializando".

## Piezas
- `stub.py`: servidor WebSocket RUDI (:14713) + HTTP de configuración (:29734). Requiere `python3`.
- `world.py`: datos falsos de `entertainmentcontrol` (grupos, fuentes, destinos).
- `services.json`, `typenames.json`, `minimal_bodies.json`: catálogo extraído del simulador.
- `enable_flags.py`: crea una copia del simulador con los flags internos y los logs de consola activados.
- `capture_with_logs.py`: Playwright; abre `#/main`, pulsa Radio y guarda los logs.

## Lo descubierto
- `useConsoleLogging:true` en `main.*.js` imprime en consola el estado de cada servicio (`isPresent: ...`), lo que permite depurar.
- Teléfono ya sale de `init` (llega a "no hay móvil conectado").
- Radio se queda en `init`: `activeSourceForGroup$` pide `/sources/src_fm` pero la petición nunca llega al servidor,
  porque el cliente marca como ausentes los recursos (`isPresent` pasa de true a false). Causa aún sin identificar.
- Los flujos de `/registry/<servicio>` no deben completarse (sin `actionCompleted`).
- Las peticiones con `autosubscribe` tampoco deben completarse.
