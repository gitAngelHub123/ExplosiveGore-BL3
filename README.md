# Explosive Gore (Explosiones con gore) - Borderlands 3

Enemies killed by **explosions burst into a big circle of blood**, inspired by the Flayer shotgun from The Pre-Sequel.

## English

### Features
- **Blow apart:** enemies get dismembered much more often when they die (uses the game's own gib system).
- **Explosive kills:** grenades, rocket launchers and Moze's Iron Bear rockets.
- **Blood amount** slider from **1 to 10** (default 10): one single circle of blood around the body that **grows with the level**. At 10: 40 blood effects at 3x size.
- **Short and clean:** each blood spray lasts **0.8 seconds** and then disappears, so nothing piles up on the map. No floating meat chunks.
- **Bullets too** (off by default): apply the gore to every kill, not only explosive ones.
- Safety limit: at most 6 gore kills per second, so huge explosions don't flood the map.
- Menu in English or Spanish ("Idioma / Language" option).

### Requirements
- Borderlands 3 (PC) with the **Python SDK** (oak-mod-manager): https://github.com/bl-sdk/oak-mod-manager

### Installation
1. Install the Python SDK if you don't have it.
2. Copy `ExplosionesGore3.sdkmod` into the game's `sdk_mods` folder.
3. Start the game: **Mods → Explosiones con gore** and enable it.

Linux / Steam Deck (Proton) launch option: `WINEDLLOVERRIDES="dsound=n,b" %command%`. If the game takes minutes to reach the menu with the SDK, use GE-Proton9-22.

Uninstall: delete `ExplosionesGore3.sdkmod`.

### Changelog
**1.0.1**
- Fix: blood sprays are now really removed after 0.8 s (BL3 has no DeactivateSystem; they used to fade on their own).

**1.0.0**
- First release.

## Español

Los enemigos que mueren por una **explosión revientan en un gran círculo de sangre**, inspirado en la escopeta Flayer de The Pre-Sequel.

### Funciones
- **Reventar en pedazos:** los enemigos se desmiembran mucho más seguido al morir (usa el sistema de pedazos del propio juego).
- **Muertes explosivas:** granadas, lanzacohetes y cohetes del Iron Bear de Moze.
- **Cantidad de sangre** de **1 a 10** (10 de inicio): un solo círculo de sangre alrededor del cuerpo que **crece con el nivel**. En 10: 40 efectos de sangre al triple de tamaño.
- **Corto y limpio:** cada chorro dura **0,8 segundos** y desaparece, así no se acumula nada en el mapa. Sin trozos de carne flotando.
- **También con balas** (apagado de inicio): aplica el gore a todas las muertes, no solo a las explosivas.
- Límite de seguridad: máximo 6 muertes con gore por segundo.
- Menú en español o inglés (opción "Idioma / Language").

### Requisitos
- Borderlands 3 (PC) con el **SDK de Python** (oak-mod-manager): https://github.com/bl-sdk/oak-mod-manager

### Instalación
1. Instala el SDK de Python si no lo tienes.
2. Copia `ExplosionesGore3.sdkmod` en la carpeta `sdk_mods` del juego.
3. Abre el juego: **Mods → Explosiones con gore** y actívalo.

Desinstalar: borra `ExplosionesGore3.sdkmod`.

## License
MIT - see [LICENSE](LICENSE).
