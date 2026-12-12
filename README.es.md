<p align="center">[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | **Español**</p>

# App Store Review Kit (macOS primero)

<p align="center"><img src="assets/demo.gif" alt="Grabación de terminal: preflight.py señala los problemas de una app de Mac de ejemplo con líneas rojas FAIL y sus soluciones; después explain.py lee una carta de rechazo, indica la directriz correspondiente, explica qué hacer a continuación y redacta la respuesta" width="900"></p>
<p align="center"><sub>Salida real de los scripts de este repositorio sobre muestras sintéticas, unos 16 segundos. ¿El GIF no se reproduce? <a href="assets/demo.mp4">Ver el MP4</a>. Para volver a grabarlo: <code>assets/demo/record.sh</code>.</sub></p>

**Qué es:** un skill para Claude Code, Codex y Cursor, más dos pequeños scripts, que revisa tu app de Mac o iOS tal como lo hará App Review, antes de que la envíes.
**Qué hace por ti:** encuentra lo que provoca el rechazo de las apps (sandbox, entitlements, firma, privacidad, metadatos), explica cualquier correo de rechazo con palabras sencillas y redacta la respuesta por ti en inglés y chino.
**Instalación en una línea:** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all`, y luego dile a tu herramienta de IA *"revisa mi app antes de enviarla"*.

MIT · por [moastar](https://moastar.com) ([@moastar01](https://x.com/moastar01)) · reglas contrastadas con las App Review Guidelines del **2026-10-16** · sin relación con Apple; no se garantiza la aprobación

## Cómo funciona

```mermaid
flowchart LR
    A[Tu app<br/>.xcarchive / .app / proyecto] --> B[preflight.py<br/>revisa la compilación]
    M[Textos de App Store<br/>y capturas de pantalla] --> B
    B --> C{¿Hay FAIL?}
    C -- sí --> D[La IA lo corrige contigo<br/>cada hallazgo incluye una solución y un enlace de Apple]
    D --> B
    C -- no --> E[Enviar con notas para revisión<br/>templates/review-notes.md]
    E --> F{App Review}
    F -- aprobada --> G[Publicada]
    F -- rechazada --> H[explain.py<br/>lee el rechazo]
    H --> I[Directriz correspondiente, pasos para corregir,<br/>borrador de respuesta EN + 中文]
    I --> D
```

Todo se ejecuta en tu ordenador. No se sube nada. No hace falta cuenta ni clave de API, y no hay más dependencias que Python 3.8+ (ya incluido en macOS con Xcode).

## Inicio rápido

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # Claude Code + Codex + ~/.agents in one go
# or: ./install.sh claude | codex | agents | cursor /path/to/app-repo | ci /path/to/app-repo
```

Después abre el proyecto de tu app en tu herramienta de IA y di una de estas frases:

- "Revisa mi app antes de enviarla a la Mac App Store."
- "Me han rechazado la app, ¿qué hago?" *(pega el mensaje de Apple)*
- "Escribe las notas para revisión (Review Notes) de esta versión."

La IA encuentra tu archivo más reciente, ejecuta las comprobaciones, corrige lo que puede en tu proyecto y te indica qué debes cambiar en App Store Connect.

También puedes ejecutar los scripts tú mismo:

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 $S/preflight.py path/to/MyAppProject
python3 $S/preflight.py MyApp.app --top 5   # only the 5 worst findings
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py -          # explain the rejection text on your clipboard
python3 $S/explain.py --rule 2.4.5         # what does a guideline mean?
```

## Salida real

De la app de prueba sintética en `tests/` (recortada):

```text
$ python3 preflight.py BadMac.app
App Store preflight  BadMac.app  [macos]

✗ FAIL CFBundleIdentifier still contains an unresolved build variable: $(PRODUCT_BUNDLE_IDENTIFIER)
         → Built bundles must contain final values. Check the build setting that should expand it.
✗ FAIL Sparkle / custom updater detected (Info.plist SUFeedURL/SUPublicEDKey) [2.4.5(vii)]
         → Mac App Store apps must update only through the Mac App Store (2.4.5(vii)). Exclude the updater from the App Store target.
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5
✗ FAIL Signing identity looks like: Developer ID Application
         → Developer ID is for distribution outside the Mac App Store (with notarization). Export via App Store Connect / Mac App Distribution instead.
✗ FAIL App Sandbox is not enabled (com.apple.security.app-sandbox) [2.4.5(i)]
         → Mac App Store apps must be sandboxed (Guideline 2.4.5(i)). Add the App Sandbox capability.
         ↗ https://developer.apple.com/documentation/security/app-sandbox
✗ FAIL Nested executable Library/LoginItems/BadHelper.app is not sandboxed [2.4.5(i)]
✗ FAIL Reason E174.1 is not valid for NSPrivacyAccessedAPICategoryUserDefaults
         → Valid codes: 1C8F.1, AC6B.1, C56D.1, CA92.1.
...
Result: FAIL 22 · WARN 9 · INFO 5 · PASS 1 · SKIP 2
```

```text
$ python3 explain.py rejection.txt --app "Demo Notes" --app-version "1.2.0 (42)"
== Rejection explained ==
Type: binary rejection
Next step: Binary rejection: fix the app, upload a NEW build with a higher build number, reply in App Store Connect, then resubmit.

1. [2.4.5(vii)] Own update mechanism (Sparkle etc.)
   Confidence: high (message names Guideline 2.4.5(vii); matched: update, Sparkle, check for updates, update mechanism)
   What it means: Mac App Store apps must be updated only through the Mac App Store; Sparkle or any custom updater, update prompts or download links are not allowed.
   How to check: Look for Sparkle.framework, SUFeedURL, 'Check for Updates' menu items or download links.
   How to fix: Exclude the updater from the App Store target (separate target or build flag) and remove the menu item and Info.plist keys.
   ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5

== Reply draft (English) ==
Hello App Review Team,

Thank you for reviewing Demo Notes. We have addressed the issues in 1.2.0 (42):

Guideline 2.4.5(vii) - Own update mechanism (Sparkle etc.)
- Change: <what you changed and where - write what you actually did>
- How to verify: <steps: open X > click Y>
...
== Reply draft (Chinese) ==
...
```

## Por qué este

| | Este kit | [app-store-compliance](https://github.com/mjmirza/app-store-compliance) | [greenlight](https://github.com/RevylAI/greenlight) | [preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills) | [appstore-review-skill](https://github.com/devsemih/appstore-review-skill) |
|---|---|---|---|---|---|
| Biblioteca de reglas | **181 reglas estructuradas**, 105 números de directriz, cada una con su significado, señales de rechazo, cómo comprobarla, cómo corregirla y un enlace de Apple, EN + 中文 (JSON) | 127 patrones de rechazo + recetas de detección en JSON | 24 reglas de análisis de código | índice de más de 100 directrices + 10 listas de comprobación | documentos de reglas |
| Mac App Store 2.4.5 en profundidad (sandbox incluidos los helpers, ítems de inicio, actualizadores, claves de licencia, root) | ✓ | ◐ | — | ◐ lista de comprobación | — |
| Revisa una **.app / .xcarchive de macOS** ya compilada | ✓ | — | — | — | — |
| Lee los entitlements y la firma desde el binario; funciona en Linux/CI | ✓ | — | — | — | — |
| Pegas un rechazo → directriz + solución + respuesta | ✓ script, EN + 中文 | guía de apelaciones | — | — | ✓ comando de IA, EN |
| Validación de códigos de motivo del manifiesto de privacidad | ✓ | ? | ? | orientación | ? |
| Límite de palabras clave en **bytes**, tamaños de capturas de Mac | ✓ | ? | ? | — | ? |
| China continental (cuentas, ICP, permisos) | ✓ | ◐ | — | ◐ | — |
| Suite de evaluación con un conjunto reservado (held-out) | ✓ | ? | ? | — | ✓ evaluaciones |
| Plantilla de CI para el repositorio de tu app | ✓ | ✓ hooks | ✓ | — | — |
| Google Play | — | ✓ | ✓ | — | ✓ |
| Licencia | MIT | ORA 2.3 | MIT | MIT | MIT |

Comprobado el 2026-12-11 a partir del README y el árbol de archivos de cada proyecto; "?" = no comprobado, "—" = no encontrado. Detalles y en qué son mejores los demás: [docs/comparison.md](docs/comparison.md). Si también publicas en Android, usa una de las herramientas para Google Play junto con este kit.

## Conversaciones de ejemplo

> **Tú:** Estoy a punto de enviar mi app de barra de menús a la Mac App Store. ¿Puedes revisarla?
> **IA:** *(encuentra el .xcarchive más reciente y ejecuta preflight.py)* Hay 3 problemas bloqueantes: el helper del ítem de inicio no está en sandbox, Sparkle sigue incluido y el texto de uso de la carpeta Escritorio está vacío. He corregido los entitlements y el Info.plist del proyecto; todavía tienes que quitar Sparkle del target de App Store (he preparado el cambio, ¿quieres que lo aplique?). Aquí tienes las notas para revisión que indican al revisor dónde está el icono de la barra de menús.

> **Tú:** *(pega)* "Guideline 2.4.5(i) - Your app incorporates entitlements that are not needed..."
> **IA:** *(ejecuta explain.py)* Se refiere a dos entitlements: `files.all` y una excepción temporal. Nada en tu código necesita `files.all`, así que lo he eliminado. La excepción la usa la función de exportación, así que la he sustituido por un panel de guardado más un marcador con ámbito de seguridad (security-scoped bookmark). Hace falta una nueva compilación. Abajo tienes el borrador de respuesta: en inglés para enviarlo y en chino para que lo revises.

> **Tú:** 我是个人开发者，第一次在中国大陆上架 Mac 应用，要注意什么？
> **IA:** 个人账号在商店显示你的法定姓名；想显示品牌名得用法人实体注册组织账号。ICP 备案号要和简体中文元数据一致，关键词 100 字节（约 33 个汉字）……需要你自己确认的地方我标了「需核实」。

## Qué comprueba

| Área | Comprobaciones |
|---|---|
| Info.plist | claves obligatorias, $(VARS) sin resolver, tipos de valor incorrectos, formato de versión/compilación, categoría, sistema mínimo, icono, clave de cifrado, claves de Sparkle |
| Textos de uso (purpose strings) | vacíos / de relleno / demasiado cortos, plataforma incorrecta, ausentes para entitlements activados o APIs usadas |
| Entitlements | sandbox en la app **y en cada helper / ítem de inicio / XPC / extensión anidado**, get-task-allow, excepciones temporales, files.all, network.server, excepciones de Hardened Runtime, formato de app group |
| Firma y perfil | sin firmar / ad-hoc, tipo de certificado (Developer ID vs. distribución vs. desarrollo), indicador de Hardened Runtime, tipo y caducidad del perfil, verificación con codesign en macOS |
| Binario | arquitecturas, SDK y sistema mínimo, SDK mínimo para subir apps de la familia iOS, símbolos de actualizadores / escalada de privilegios, ejecutables dañados |
| Manifiesto de privacidad | estructura, las 5 categorías y los 17 códigos de motivo, códigos solo para SDK, dominios de seguimiento, uso no declarado, frameworks sin manifiesto |
| Heurísticas del código fuente | frameworks privados, rutas de usuario escritas en el código, indicadores de detección de la revisión (2.5.19), interfaz de clave de licencia, ítems de inicio, Accesibilidad / captura de pantalla, pagos de terceros, eliminación de cuenta, inicio de sesión social sin una opción equivalente, Lorem ipsum, otras plataformas |
| Preparación para la subida | atributo com.apple.quarantine (macOS), icono de 1024 px, icns |
| Metadatos | longitudes (palabras clave en bytes UTF-8), campos ausentes, URL, HTML, palabras sobre precios, otras plataformas, nombres de marcas de IA para China continental |
| Capturas de pantalla | tamaños de Mac, canal alfa, de 1 a 10 por conjunto |

Limitaciones: las heurísticas pueden equivocarse; no puede ejecutar tu app, juzgar cuestiones de diseño o de modelo de negocio, ni ver la configuración de App Store Connect. En Linux/Windows la firma se analiza, pero no se verifica criptográficamente (para eso, ejecútalo en un Mac).

## Ejecútalo en cada commit (GitHub Actions)

```bash
./install.sh ci /path/to/your-app-repo     # copies the checker + .github/workflows/appstore-preflight.yml
```

Haz commit y push. Cada push genera un informe en el resumen del trabajo y falla si hay algún FAIL. No hacen falta secretos ni certificados. Los ajustes (carpeta del proyecto, archivo de metadatos, idioma, modo estricto) están al principio del archivo del workflow.

## Pruebas y evaluación

```bash
python3 -m unittest            # 34 tests
python3 tests/run_eval.py      # scores the whole kit
```

```text
appstore-review evaluation
--------------------------------------------------------
preflight scenarios                  9 / 9    100.0%
rejection matching (tuning set)     38 / 38   100.0%
rejection matching (held-out set)   12 / 12   100.0%
robustness (odd inputs, no crash)   18 / 18   100.0%
rule library                       181 rules, 105 guideline numbers, 168 macOS / 166 iOS, 47 linked to preflight checks
rule library integrity             OK
```

Los mensajes de rechazo son sintéticos, escritos para este proyecto imitando el estilo de App Review; no son casos reales. El conjunto reservado se escribió después del ajuste: su primera ejecución obtuvo 11/12 (91,7 %) y el fallo se corrigió, así que considera el 100 % como un resultado optimista. Los datos de prueba se generan desde cero (archivos Mach-O diminutos, perfiles falsos); no hay datos de apps, certificados ni cuentas reales. `python3 tests/check_links.py` comprueba todos los enlaces de Apple (necesita red).

## Preguntas frecuentes

- **¿Necesito conocer los entresijos de Xcode?** No. Pregúntale a tu herramienta de IA; el skill le indica dónde mirar y qué ejecutar.
- **¿Se envía mi código a algún sitio?** No. Los scripts solo leen archivos locales e imprimen un informe.
- **¿Pasar las comprobaciones significa que me aprobarán?** No. App Review también valora el diseño, el modelo de negocio y el comportamiento. El kit elimina los rechazos que se pueden evitar.
- **¿De dónde vienen las reglas?** De las App Review Guidelines y la documentación para desarrolladores de Apple, parafraseadas; cada regla enlaza a su fuente. Los puntos no verificados están marcados como "needs verification".

## Contenido

```text
skills/appstore-review/
  SKILL.md            entry point for the AI: when to use, steps, output format
  scripts/            preflight.py (checker), explain.py (rejections, rule lookup, reply drafts)
  data/rules.json     181 rules, bilingual, machine-readable
  references/         macOS, privacy, metadata & screenshots, workflow, rejections, replies, China mainland, sources
  templates/          review notes, checklist, metadata.json, PrivacyInfo.xcprivacy, entitlements, GitHub Actions
integrations/         Cursor rule, Codex AGENTS.md snippet
assets/               animation (GIF/MP4, EN + 中文), GitHub cover image; assets/demo/ re-records them
tests/                unit tests, evaluation suite, synthetic fixtures, link checker
cases/                anonymized real-world cases (contributions welcome)
docs/comparison.md    competitor notes with sources
```

## Contribuir

**Para mantenedores:** para que se muestre la imagen de portada cuando se comparta el repositorio, abre el repositorio en GitHub → *Settings* → *General* → *Social preview* → *Edit* → *Upload an image…* y elige `assets/social-preview.png` (1280×640).

Los cambios en las reglas necesitan un enlace de Apple. Las historias reales de rechazos van en [cases/](cases/README.md). Consulta [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

MIT © moastar. "App Store", "Mac App Store" y "Xcode" son marcas comerciales de Apple Inc.
