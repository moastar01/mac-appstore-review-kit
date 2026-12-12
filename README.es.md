<p align="center"><a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.ja.md">日本語</a> | <a href="README.ko.md">한국어</a> | <b>Español</b></p>

# Mac App Store Review Kit: evita rechazos de App Store (skill para Claude Code, Codex y Cursor)

<p align="center"><a href="https://github.com/moastar01/mac-appstore-review-kit/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/moastar01/mac-appstore-review-kit/tests.yml?branch=main&label=CI" alt="CI status"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/blob/main/LICENSE"><img src="https://img.shields.io/github/license/moastar01/mac-appstore-review-kit" alt="License: MIT"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit/releases"><img src="https://img.shields.io/github/v/release/moastar01/mac-appstore-review-kit" alt="Latest release"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/README-EN%20%7C%20%E4%B8%AD%E6%96%87%20%7C%20%E6%97%A5%E6%9C%AC%E8%AA%9E%20%7C%20%ED%95%9C%EA%B5%AD%EC%96%B4%20%7C%20ES-blue" alt="README languages: English, Chinese, Japanese, Korean, Spanish"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Claude%20Code-skill-orange" alt="Claude Code skill"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/Codex%20%7C%20Cursor-supported-lightgrey" alt="Codex and Cursor supported"></a> <a href="https://github.com/moastar01/mac-appstore-review-kit"><img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python 3.8+, no dependencies"></a></p>

**Evita los rechazos de App Store antes de enviar.** Un skill de código abierto y un verificador previo para herramientas de programación con IA que conocen las Guías de App Review (2.1, 4.3, 5.1.1, 2.4.5), el sandbox y Hardened Runtime de la Mac App Store, la notarización y Developer ID, los manifiestos de privacidad y ITMS-91053. Primero macOS, también iOS.

<p align="center"><img src="assets/demo.gif" alt="Grabación de terminal: preflight.py señala los problemas de una app de Mac de ejemplo con líneas rojas FAIL y sus soluciones; después explain.py lee una carta de rechazo, indica la directriz correspondiente, explica qué hacer a continuación y redacta la respuesta" width="900"></p>
<p align="center"><sub>Salida real de los scripts de este repositorio sobre muestras sintéticas, unos 16 segundos. ¿El GIF no se reproduce? <a href="assets/demo.mp4">Ver el MP4</a>. Para volver a grabarlo: <code>assets/demo/record.sh</code>.</sub></p>

**App Store Review Kit** es un skill de código abierto (MIT) para **Claude Code, Codex y Cursor**, más dos scripts de Python sin dependencias, que revisa tu app de Mac o iOS contra las **Guías de App Review** antes de enviarla y explica el **rechazo de App Store** si llega. `preflight.py` inspecciona un `.xcarchive`, `.app`, `.ipa` o proyecto de Xcode (sandbox y entitlements, firma de código, Hardened Runtime, Info.plist, manifiesto de privacidad y APIs de motivo obligatorio, cadenas de propósito, metadatos, capturas). `explain.py` convierte un correo de rechazo o un error ITMS en la guía correspondiente, una solución y un borrador de respuesta para App Store Connect. Da **prioridad a la Mac App Store** (con la guía 2.4.5 en profundidad), cubre iOS e incluye una biblioteca de 181 reglas en inglés y chino. Todo se ejecuta en local.

**Instalación en una línea:** `git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all` y dile a tu herramienta de IA *"revisa mi app antes de enviarla"*.

MIT · por [moastar](https://moastar.com) ([@moastar01](https://x.com/moastar01)) · reglas revisadas contra las Guías de App Review del **2026-10-16** · sin relación con Apple, no garantiza la aprobación

Ir a: [Por qué existe y para quién es](#por-qué-existe-y-para-quién-es) · [Funciones](#funciones) · [Inicio rápido (30 segundos)](#inicio-rápido-30-segundos) · [Salida real](#salida-real) · [Rechazos habituales de App Store que detecta](#rechazos-habituales-de-app-store-que-detecta) · [En qué se diferencia de otros skills de revisión de App Store](#en-qué-se-diferencia-de-otros-skills-de-revisión-de-app-store) · [Preguntas frecuentes](#preguntas-frecuentes) · [Hoja de ruta](#hoja-de-ruta)

## Por qué existe y para quién es

Muchos rechazos de App Store salen de la misma lista corta de causas: un helper sin sandbox, un entitlement innecesario, Sparkle olvidado en la versión de la Mac App Store, una cadena de propósito vaga, una declaración que falta en el manifiesto de privacidad, un revisor que no encontró una función de la barra de menús. Cada una cuesta varios días de revisión. Este kit hace que tu herramienta de IA las compruebe antes y que lea bien el rechazo si aun así llega.

**Es para ti si:**

- eres desarrollador independiente o parte de un equipo pequeño y publicas en la **Mac App Store** (o iOS) y quieres menos rechazos;
- usas **Claude Code, Codex o Cursor** y quieres que la IA aplique reglas reales de App Review en vez de adivinar;
- publicas la misma app por **Developer ID (notarizada, fuera de la tienda) y por la Mac App Store** y mezclas las dos compilaciones;
- acabas de recibir un correo de rechazo o un **error de subida ITMS-xxxxx** y necesitas saber qué significa y qué responder;
- publicas desde **China continental** (número ICP, metadatos en chino simplificado, tipo de cuenta): consulta `references/china-mainland.md`.

**No es** una garantía de aprobación, ni sustituye leer las guías de Apple, ni es una herramienta para Google Play.

## Funciones

- **Verificador previo** (`preflight.py`) para `.xcarchive`, `.app`, `.ipa`, carpetas de proyecto, `Info.plist`, `.entitlements` y `PrivacyInfo.xcprivacy`. Lee la firma y los entitlements directamente del binario Mach-O, así que también funciona en Linux y en CI. En un Mac añade `codesign --verify` y la comprobación de cuarentena.
- **Explicador de rechazos** (`explain.py`): pega el mensaje de Apple y obtén la guía, qué tan segura es la coincidencia, qué revisar, cómo corregirlo y un borrador de respuesta en inglés y chino. Reconoce códigos ITMS.
- **181 reglas estructuradas**, 105 números de guía, 168 para macOS y 166 para iOS, cada una con significado, señales de rechazo, cómo comprobarlo, cómo corregirlo y enlace a Apple (`data/rules.json`, inglés + 中文).
- **Guía 2.4.5 de la Mac App Store en profundidad:** sandbox en la app *y en cada helper, elemento de inicio de sesión y servicio XPC*, entitlements y excepciones temporales, inicio al abrir sesión, claves de licencia, actualizadores, permisos de root.
- **Validación del manifiesto de privacidad:** las 5 categorías de APIs de motivo obligatorio y 17 códigos de motivo, códigos solo para SDK, dominios de rastreo, APIs usadas pero no declaradas, frameworks sin manifiesto.
- **Firma y distribución:** certificado Developer ID frente a Apple Distribution, indicador de Hardened Runtime, tipo y caducidad del perfil de aprovisionamiento, notas sobre notarización.
- **Metadatos y capturas:** longitudes de campos (palabras clave en bytes UTF-8), tamaños de captura de Mac, canal alfa, menciones de otras plataformas.
- **Plantillas:** Review Notes, lista de verificación de envío, `PrivacyInfo.xcprivacy`, entitlements y un flujo de GitHub Actions para el repositorio de tu app.
- **Funciona donde trabajas:** Claude Code (`~/.claude/skills`), Codex (`~/.codex/skills` y un fragmento de AGENTS.md), Cursor (`.cursor/rules`), la carpeta compartida `~/.agents/skills`, o Python directo en CI.
- **Privado por diseño:** sin subir nada, sin cuenta, sin clave de API, solo la biblioteca estándar de Python 3.8+.
- **README en 6 idiomas:** English, 简体中文, 繁體中文, 日本語, 한국어, Español.

## Inicio rápido (30 segundos)

```bash
git clone https://github.com/moastar01/mac-appstore-review-kit
cd mac-appstore-review-kit
./install.sh all          # Claude Code + Codex + ~/.agents de una vez
# o: ./install.sh claude | codex | agents | cursor /ruta/a/tu-app | ci /ruta/a/tu-app
```

Abre el proyecto de tu app en tu herramienta de IA y di una de estas frases:

- "Revisa mi app antes de enviarla a la Mac App Store."
- "Me han rechazado la app con este mensaje, ¿qué hago?" (pega el mensaje de Apple)
- "Escribe las Review Notes de esta versión."

La IA encuentra tu archivo más reciente, ejecuta las comprobaciones, corrige en tu proyecto lo que pueda y te dice qué cambiar en App Store Connect. También puedes ejecutar los scripts tú mismo:

```bash
S=skills/appstore-review/scripts
python3 $S/preflight.py ~/Library/Developer/Xcode/Archives/2026-12-11/MyApp.xcarchive
python3 $S/preflight.py path/to/MyAppProject
python3 $S/preflight.py MyApp.app --top 5   # solo los 5 peores hallazgos
python3 $S/preflight.py --metadata metadata.json --screenshots shots/
pbpaste | python3 $S/explain.py -          # explica el rechazo que tienes en el portapapeles
python3 $S/explain.py --rule 2.4.5         # ¿qué significa una guía?
```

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

## Salida real

Capturada ejecutando los scripts de este repositorio sobre la app de prueba sintética y un error de subida sintético de `tests/` (recortada). Los informes también se pueden imprimir en chino con `--lang zh`.

```text
$ python3 preflight.py BadMac.app --top 8
App Store preflight  BadMac.app  [macos]

✗ FAIL CFBundleIdentifier still contains an unresolved build variable: $(PRODUCT_BUNDLE_IDENTIFIER)
         → Built bundles must contain final values. Check the build setting that should expand it.
✗ FAIL CFBundleShortVersionString '1.0 beta' is not period-separated integers
         → Use a version such as 1.2.0 (digits and periods only).
         ↗ https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleshortversionstring
✗ FAIL CFBundleVersion 'build-7' is not one to three period-separated integers
         → Use a build number such as 42 or 1.0.42, and increase it for every upload.
         ↗ https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion
✗ FAIL No app icon reference found (CFBundleIconName / CFBundleIconFile)
         → Add an AppIcon set to the asset catalog and select it as the target's App Icon.
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.1
✗ FAIL Sparkle / custom updater detected (Info.plist SUFeedURL/SUPublicEDKey) [2.4.5(vii)]
         → Mac App Store apps must update only through the Mac App Store (2.4.5(vii)). Exclude the updater from the App Store target.
         ↗ https://developer.apple.com/app-store/review/guidelines/#2.4.5
✗ FAIL NSCameraUsageDescription is empty or a placeholder: '' [5.1.1]
         → Write a specific sentence: what you access and how the user benefits. Empty or generic purpose strings are a common 5.1.1 rejection.
         ↗ https://developer.apple.com/documentation/bundleresources/protected-resources
✗ FAIL Signing identity looks like: Developer ID Application
         → Developer ID is for distribution outside the Mac App Store (with notarization). Export via App Store Connect / Mac App Distribution instead.
✗ FAIL App Sandbox is not enabled (com.apple.security.app-sandbox) [2.4.5(i)]
         → Mac App Store apps must be sandboxed (Guideline 2.4.5(i)). Add the App Sandbox capability.
         ↗ https://developer.apple.com/documentation/security/app-sandbox
         … 31 more findings not shown (drop --top to see all)

Result: FAIL 22 · WARN 9 · INFO 5 · PASS 1 · SKIP 2
Passing does not guarantee approval; App Review also judges what no script can see.
Understand a finding: python3 explain.py --rule <guideline, e.g. 2.4.5>
```

```text
$ cat upload-error.txt
ITMS-91053: Missing API declaration - Your app's code in the "Demo Notes" file references one or
more APIs that require reasons, including the following API categories:
NSPrivacyAccessedAPICategoryUserDefaults. While no action is required at this time, starting May 1,
2024, when you upload a new app or app update, you must include a NSPrivacyAccessedAPITypes array in
your app's privacy manifest to provide approved reasons for these APIs.

$ python3 explain.py upload-error.txt --app "Demo Notes" --app-version "1.2.0 (42)"
== Rejection explained ==
Type: upload issue
Next step: Upload/processing issue: fix the build or Info.plist and upload again; no reply to App Review is needed.
Mentioned keys/codes: ITMS-91053, NSPrivacyAccessedAPICategoryUserDefaults

1. [5.1.1] Missing API declaration in privacy manifest
   Confidence: medium (inferred from wording; matched: Missing API declaration, NSPrivacyAccessedAPIType, privacy manifest, NSPrivacyAccessedAPICategory)
   What it means: If your code or SDKs use required-reason APIs (file timestamps, system boot time, disk space, active keyboards, UserDefaults), declare each category with an approved reason in PrivacyInfo.xcprivacy. Apple's article names iOS, iPadOS, tvOS, visionOS and watchOS.
   How to check: Run preflight.py; it validates categories and reason codes and finds undeclared use.
   How to fix: Add PrivacyInfo.xcprivacy to the app target (template in templates/), pick reasons that match your use, update SDKs that ship their own manifests.
   preflight.py checks: pm_missing, pm_bad_cat, pm_bad_reason, pm_sdk_reason, pm_no_reasons, pm_undeclared, pm_framework
   ↗ https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api

(the output continues with reply drafts in English and Chinese)
```

```text
$ python3 explain.py --rule 4.3
1. [4.3(a)] Spam: multiple bundle IDs of the same app
   What it means: Don't submit several apps that are essentially the same (per city, per theme); combine them using IAP or settings.
   How to check: Compare with your other apps' features and binaries.
   How to fix: Merge into one app; explain differences if they're truly distinct.
   ↗ https://developer.apple.com/app-store/review/guidelines/#4.3

2. [4.3(b)] Spam: saturated category without unique value
   What it means: Apps indistinguishable from what's already widely available (flashlight, fortune, dating, wallpapers...) are rejected unless they offer a unique, high-quality experience.
   How to check: List what's unique compared to the top 5 apps in the category.
   How to fix: Add distinctive features and describe them clearly in the reply and Review Notes.
   ↗ https://developer.apple.com/app-store/review/guidelines/#4.3
```

## Rechazos habituales de App Store que detecta

Los números de guía y códigos ITMS de la tabla proceden de la biblioteca de reglas del kit (`data/rules.json`). Detalles y enlaces de Apple: `python3 explain.py --rule <número>` o las [guías](https://moastar01.github.io/mac-appstore-review-kit/) (en inglés).

| Guía / código | Qué significa | Comprobación automática |
|---|---|:-:|
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | La app se cerró, se congeló o tuvo errores durante la revisión (el clásico rechazo 2.1 App Completeness) | — |
| **[2.1(a)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | El revisor no pudo iniciar sesión: no hay cuenta de demostración ni modo demo | — |
| **[2.1(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)** | Compras dentro de la app no encontradas, no enviadas con la versión o que no funcionan | — |
| **[2.4.5(i)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | App de Mac sin sandbox (incluidos helpers y elementos de inicio) o que pide entitlements que no necesita | ✓ |
| **[2.4.5(iii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Se inicia al abrir sesión o sigue ejecutándose tras cerrarla sin el consentimiento del usuario | ✓ |
| **2.4.5(vi)** | Pantalla de licencia, números de serie o protección anticopia propia en la versión de la Mac App Store | ✓ |
| **[2.4.5(vii)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)** | Mecanismo de actualización propio (Sparkle, etc.) en la versión de la Mac App Store | ✓ |
| **2.5.1** | API no pública o framework privado en el binario | ✓ |
| **2.5.14** | Grabar la pantalla, las pulsaciones o el portapapeles sin consentimiento ni indicador visible | ✓ |
| **3.1.1** | Funciones digitales desbloqueadas sin usar compras dentro de la app | ✓ |
| **3.1.2(c)** | Pantalla de suscripción sin precio, periodo, condiciones de renovación ni enlaces a Términos y Privacidad | — |
| **[4.2](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)** | Funcionalidad mínima (4.2): un envoltorio web o muy poco valor nativo | — |
| **[4.3(a) / 4.3(b)](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)** | Spam (4.3): apps o Bundle IDs casi idénticos, o una categoría saturada sin nada único | — |
| **4.8** | Inicio de sesión de terceros sin una alternativa equivalente que respete la privacidad, como Iniciar sesión con Apple | ✓ |
| **5.1.1(i)** | Falta el enlace a la política de privacidad, o no funciona, en la app o en App Store Connect | ✓ |
| **[5.1.1(ii)](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | Cadena de propósito vaga o vacía (por ejemplo NSCameraUsageDescription) | ✓ |
| **5.1.1(v)** | Creación de cuenta sin poder eliminar la cuenta dentro de la app | ✓ |
| **5.2.5** | Icono o interfaz muy parecidos a una app de Apple como Finder | — |
| **[ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | Correo de subida: ITMS-91053 "Missing API declaration". El código usa una API de motivo obligatorio (UserDefaults, marcas de tiempo de archivos, tiempo de arranque, espacio en disco, teclados) sin motivo en PrivacyInfo.xcprivacy | ✓ |
| **[ITMS-91061](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)** | Correo de subida: ITMS-91061 "Missing privacy manifest". Un SDK de terceros de la lista se incluye sin manifiesto de privacidad | ✓ |
| **[ITMS-90683](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)** | Correo de subida: ITMS-90683 "Missing purpose string". Se referencia una API que requiere permiso, pero Info.plist no tiene la descripción de uso | ✓ |

<sub>✓ = `preflight.py` lo comprueba automáticamente; — = lo cubren `explain.py`, las referencias y la lista de verificación. Que tu caso concreto pase lo decide siempre App Review.</sub>

## Guías (también en el sitio web)

Páginas breves y prácticas (en inglés) escritas a partir de las referencias del kit. También están publicadas en **[moastar01.github.io/mac-appstore-review-kit](https://moastar01.github.io/mac-appstore-review-kit/)**:

- [Guideline 2.1 App Completeness: cómo corregir el rechazo](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/)
- [Guideline 4.3 Spam: apps duplicadas y categorías saturadas](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/)
- [Guideline 4.2 Minimum Functionality](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-2-minimum-functionality/)
- [Guideline 5.1.1 privacidad y cadenas de propósito](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/)
- [Manifiesto de privacidad e ITMS-91053 Missing API declaration](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/)
- [Sandbox, entitlements y Hardened Runtime en la Mac App Store (2.4.5)](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/)
- [Notarización, Developer ID frente a Mac App Store](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/)
- [Cómo responder a App Review y apelar un rechazo](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/)
- [Lista de verificación de envío a la Mac App Store](https://moastar01.github.io/mac-appstore-review-kit/mac-app-store-submission-checklist/)
- [FAQ](https://moastar01.github.io/mac-appstore-review-kit/faq/)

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

## En qué se diferencia de otros skills de revisión de App Store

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

### ¿Cómo soluciono un rechazo de la guía 2.1 (App Completeness)?
La 2.1 es el cajón de sastre de "el revisor no pudo usar tu app". Reproduce el problema en un Mac o cuenta limpios con el sistema más reciente, simbolica el registro de fallos, elimina el contenido de relleno, da al revisor una cuenta o modo demo, mantén los servidores activos durante la revisión y comprueba que los productos de compra dentro de la app estén asociados a la versión (2.1(b)). Después sube el número de compilación, responde en App Store Connect con lo que cambió y vuelve a enviar. `python3 explain.py rejection.txt` redacta la respuesta. Guía más larga (en inglés): [Guideline 2.1](https://moastar01.github.io/mac-appstore-review-kit/guideline-2-1/).

### ¿Qué es ITMS-91053 "Missing API declaration"?
Es un mensaje de subida de App Store Connect: tu código, o un SDK de terceros, llama a una API que Apple clasifica como de *motivo obligatorio* (marcas de tiempo de archivos, tiempo de arranque del sistema, espacio en disco, teclados activos, UserDefaults), pero el `PrivacyInfo.xcprivacy` del paquete no declara un motivo aprobado. Añade una entrada `NSPrivacyAccessedAPITypes` con la categoría y un código de motivo (por ejemplo `CA92.1` si solo tu app usa UserDefaults), en la app y en cada framework que lo necesite. `preflight.py` valida categorías y códigos y avisa de las APIs usadas pero no declaradas. El artículo de Apple nombra las plataformas de la familia iOS; si tu app es solo para macOS, revisa lo que diga Apple en ese momento. Guía: [manifiesto de privacidad e ITMS-91053](https://moastar01.github.io/mac-appstore-review-kit/privacy-manifest-itms-91053/).

### ¿Por qué rechazaron mi app de Mac por el sandbox (guía 2.4.5(i))?
Las apps de la Mac App Store deben usar sandbox, incluido cada helper, elemento de inicio y servicio XPC anidado. Causas típicas: un helper sin `com.apple.security.app-sandbox`, entitlements que la app no usa, `files.all`, una excepción temporal o `network.server` sin explicación. Elimina lo que no necesites, pasa a archivos elegidos por el usuario más marcadores con ámbito de seguridad y explica el resto en las Review Notes. Guía: [sandbox y Hardened Runtime](https://moastar01.github.io/mac-appstore-review-kit/mac-sandbox-hardened-runtime/).

### Developer ID frente a Mac App Store: ¿cuál necesito y hace falta notarizar?
Son dos canales de distribución. **Mac App Store:** pasa por App Review, sandbox obligatorio, firma Apple Distribution / Mac App Distribution, actualizaciones solo por la tienda, compras dentro de la app para desbloqueos digitales; no hace falta notarizar. **Developer ID (tu propia web):** sin App Review, sandbox opcional, Hardened Runtime y notarización obligatorios, actualizador propio (por ejemplo Sparkle). Muchas apps publican en ambos con destinos distintos del mismo código. Guía: [notarización, Developer ID frente a Mac App Store](https://moastar01.github.io/mac-appstore-review-kit/notarization-developer-id-vs-mac-app-store/).

### ¿Cómo respondo a App Review?
Responde en el Resolution Center de App Store Connect, sé concreto, contesta exactamente lo que se preguntó y explica qué cambiaste y cómo comprobarlo. Si el revisor se equivocó, explica cómo llegar a la función y adjunta una breve grabación de pantalla. No pidas revisión acelerada en la respuesta; usa el formulario Contact Us de Apple. Las apelaciones van al App Review Board, una por app. El kit incluye plantillas en inglés y chino: R1 (corregido), R2 (aclaración), R3 (información) y A1 (apelación). Guía: [cómo responder a App Review](https://moastar01.github.io/mac-appstore-review-kit/how-to-reply-to-app-review/).

### ¿Qué significa la guía 4.3 Spam y cómo respondo?
La 4.3 apunta a varias apps casi idénticas (4.3(a)) y a categorías llenas de apps parecidas (4.3(b)). Une los duplicados en una sola app con compras dentro de la app o ajustes, y explica en la respuesta y en las Review Notes qué es realmente distinto. Guía: [Guideline 4.3](https://moastar01.github.io/mac-appstore-review-kit/guideline-4-3/).

### ¿Por qué rechazaron mi app por la guía 5.1.1 (privacidad)?
Motivos habituales: falta el enlace a la política de privacidad en la app y en App Store Connect, cadena de propósito vaga o vacía, pedir datos innecesarios y crear cuentas sin poder eliminarlas dentro de la app. Escribe una frase concreta por permiso y pídelo en el momento de uso. Guía: [5.1.1 cadenas de propósito](https://moastar01.github.io/mac-appstore-review-kit/guideline-5-1-1-purpose-strings/).

### ¿Se permite Sparkle en la Mac App Store?
No. La guía 2.4.5(vii) indica que las apps de la Mac App Store se actualizan solo mediante la Mac App Store. Deja Sparkle en tu versión Developer ID y exclúyelo del destino de App Store; el verificador detecta el framework y la clave `SUFeedURL`.

### ¿Funciona con Claude Code, Codex y Cursor?
Sí. `./install.sh claude` lo instala como skill de Claude Code, `codex` como skill de Codex con un fragmento de AGENTS.md, `cursor` añade una regla y un skill de Cursor al repositorio de tu app, `agents` usa la carpeta compartida `~/.agents/skills` y `all` hace de una vez las tres primeras instalaciones a nivel de usuario. Los scripts son Python normal, así que cualquier otra herramienta o tu CI también puede ejecutarlos.

### ¿Necesito saber cómo funciona Xcode por dentro?
No. Pídeselo a tu herramienta de IA; el skill le dice dónde mirar y qué ejecutar.

### ¿Se envía mi código a algún sitio?
No. Los scripts solo leen archivos locales e imprimen un informe. Sin cuenta, sin clave de API, sin acceso a la red.

### ¿Funciona en Linux o Windows?
Sí, incluido GitHub Actions en Ubuntu. Allí la firma se analiza, pero no se verifica criptográficamente; ejecútalo en un Mac para `codesign --verify` y la comprobación de cuarentena.

### ¿Pasar las comprobaciones significa que me aprobarán?
No. App Review también juzga el diseño, el modelo de negocio y el comportamiento. El kit elimina los rechazos evitables.

### ¿De dónde salen las reglas?
De las Guías de App Review y la documentación para desarrolladores de Apple, parafraseadas; cada regla enlaza con su fuente. Los puntos sin verificar están marcados como "needs verification".

## Hoja de ruta

Ideas sin orden ni fechas. Se agradecen issues y pull requests.

- Casos reales de rechazo anonimizados de otros desarrolladores en [cases/](cases/README.md).
- Verificar con las páginas actuales de Apple los puntos "needs verification" que quedan en `references/sources.md`.
- Asociar más errores de subida de App Store Connect (ITMS) a reglas y comprobaciones.
- Más comprobaciones para visionOS, tvOS y watchOS.
- Ejemplos de fastlane y Xcode Cloud junto a la plantilla de GitHub Actions.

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

## ¿También distribuyes fuera de la App Store?

Para compilaciones con **Developer ID** (tu web, Homebrew, actualizaciones con Sparkle) usa el proyecto hermano **[Mac Release Kit](https://github.com/moastar01/mac-release-kit)**: verificador sin conexión y skill para codesign, Hardened Runtime, notarytool, stapler, Gatekeeper, DMG/zip, appcast de Sparkle con EdDSA y casks de Homebrew, con explicación de errores de notarización. Este kit se centra en los envíos a la App Store y App Review.

## Contribuir

Los cambios en las reglas necesitan un enlace de Apple. Las historias reales de rechazos van en [cases/](cases/README.md). Consulta [CONTRIBUTING.md](CONTRIBUTING.md).

## Si te ayudó

Si este kit te ahorró un rechazo o una vuelta de revisión, una ⭐ en el repositorio ayuda a que otros desarrolladores lo encuentren. ¿Conoces a alguien atascado con un correo de rechazo? Comparte esta página. Lo más útil que puedes aportar son casos reales de rechazo anonimizados y correcciones de reglas: consulta [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

MIT © moastar. "App Store", "Mac App Store" y "Xcode" son marcas comerciales de Apple Inc.
