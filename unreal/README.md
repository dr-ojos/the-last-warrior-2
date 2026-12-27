# Unreal

No está instalado y no hay proyecto creado. Revisado el 27 de diciembre de 2026.

## Antes de instalar

La [página de Epic para macOS](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine) llega hasta Unreal 5.8:

| | Pide Epic | Este Mac |
| --- | --- | --- |
| Procesador | M3 recomendado | M5 |
| Memoria | 16 GB mínimo, 32 GB recomendados | 24 GB |
| macOS | 14.5 mínimo, 15 recomendado | 26.7.3, más nuevo que el recomendado |
| Xcode | 26.0 mínimo, 26.1.1 recomendado. **La 26.4 no es compatible** | No instalado |
| Disco | Mira el tamaño en el lanzador | Unos 106 GB libres |

No instales la última versión de Xcode de la App Store sin comprobar antes que Unreal la admita.

## Pasos

1. Instala una versión compatible de Xcode.
2. Descarga Epic Games Launcher de [unrealengine.com](https://www.unrealengine.com/download), entra con tu cuenta y acepta su licencia.
3. Instala Unreal desde el lanzador y crea aquí el proyecto con la plantilla Third Person.
4. Importa `salida/personajes/guerrero.fbx` y comprueba escala, orientación y nombres de hueso.

## Qué usar dentro de Unreal

- **Gameplay Ability System** para habilidades, daño y estados.
- **Motion Warping** para que los golpes lleguen al rival.
- **IK Retargeter** para compartir animaciones entre cuerpos.
- **PCG** para poblar escenarios, y **Niagara** para efectos.
- **MetaHuman** solo si se busca realismo. Las fuentes consultadas se contradicen sobre usarlo en un juego hecho con otro motor: lee la licencia de Epic antes de llevar uno a Three.js.
