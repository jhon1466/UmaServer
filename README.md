<div align="center">

<img src="umaps-app/public/icon.png" alt="UmaServer" width="140" />

# UmaServer

**Servidor privado de *Umamusume: Pretty Derby* (Global & JP) con aplicación de escritorio y panel UmaPS Admin**

[![Release](https://img.shields.io/github/v/release/jhon1466/UmaServer?style=plastic&color=ec4899&label=release)](https://github.com/jhon1466/UmaServer/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/jhon1466/UmaServer/total?style=plastic&color=f59e0b)](https://github.com/jhon1466/UmaServer/releases)
[![Last commit](https://img.shields.io/github/last-commit/jhon1466/UmaServer?style=plastic&color=f59e0b)](https://github.com/jhon1466/UmaServer/commits)

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=plastic&logo=python&logoColor=white)
![Tauri](https://img.shields.io/badge/Tauri-2-24C8DB?style=plastic&logo=tauri&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?style=plastic)
![Steam](https://img.shields.io/badge/Steam-Global%20%7C%20JP-1b2838?style=plastic&logo=steam&logoColor=white)

<a href="https://github.com/jhon1466/UmaServer/releases/latest"><img src="https://img.shields.io/badge/Descargar%20UmaPS-ec4899?style=plastic&logo=github&logoColor=white" alt="Descargar UmaPS" /></a>
<a href="https://discord.gg/sfPVdxpv98"><img src="https://img.shields.io/badge/%C3%9Anete%20a%20Discord-5865F2?style=plastic&logo=discord&logoColor=white" alt="Discord" /></a>
<a href="https://ko-fi.com/jhon1466"><img src="https://img.shields.io/badge/Ap%C3%B3yame%20en%20Ko--fi-FF5E5B?style=plastic&logo=ko-fi&logoColor=white" alt="Apóyame en Ko-fi" /></a>

**Español** · [English](README.en.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

Servidor Global (`https://127.0.0.1:8443` · Admin `8189`) · Servidor JP (`https://127.0.0.1:8444` · Admin `8190`)

</div>

---

## Comunidad

<div align="center">

<a href="https://discord.gg/sfPVdxpv98"><img src="https://img.shields.io/badge/Discord-%C3%9Anete%20a%20Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white&labelColor=404EED" alt="Discord" height="40" /></a>

¿Dudas, errores o sugerencias? Únete al **servidor de Discord**: ahí se anuncian las actualizaciones, se reportan fallos y se ayuda con la instalación.

</div>

---

## ¿Qué puedes hacer en el juego?

UmaServer emula localmente el servidor de *Umamusume: Pretty Derby* para las versiones de **Steam Global** y **Steam JP**, con motor de simulación de carreras en Rust y control total sobre tu cuenta y eventos.

### Modo Carrera (Training / Single Mode)

- **15 escenarios jugables** (según región y `master.mdb`): URA Finale, Unity Cup, Make a New Track (Trackblazer), Grand Live, Grand Masters, Project L'Arc, U.A.F. Ready GO!, Great Food Festival, Run! Mecha Umamusume, The Twinkle Legends, Design Your Island, Yukoma Hot Springs, Beyond Dreams, Festa y Ramen.
- **Simulación completa de carreras en Rust** (`race_exact_rs` / `race_engine_rs`) con datos de pista extraídos automáticamente de tu instalación del juego.
- **Eventos de historia, eventos secretos, cartas Pal, pistas de habilidades, evolución de skills (JP), chispas/herencia (Inspiration) y epítetos/títulos**, además de guardado de veteranas entrenadas.

### Modos Competitivos y Carreras

- **Team Trials (`team_stadium`)**: edición de equipos, ascensos de clase, cajas de victoria, generación de rivales y uso completo de ítems de carrera (*Pleasing Parfait*, *Sunshine/Rainfall Doll*, *Inner/Outer Post Raffle Ball*).
- **Champions Meeting**: fases completas (selección de liga, Ronda 1, Ronda 2 y Finales) con control de reloj/fases y pools de oponentes desde el panel.
- **League of Heroes**: modo completo con ítems de carrera y puntuación por rondas.
- **Daily Races, Daily Legend Races y Legend Races**.
- **Practice Races, Room Matches y Main Story Races**.

### Eventos y Actividades

- **Story Events**, **Agnes Tachyon's Factor Research**, **Trainer Aptitude Test** (*Training Challenge*), **Challenge Match**, **Team Building**, **Transfer Requests**, **Campaign Walking**, **Map Events**, **Login Bonuses** y **Misiones**.
- Programación y sincronización de fechas (`date_sync` y `event_schedule`) para activar o revivir eventos y temas de pantalla principal cuando quieras.

### Gacha, Tienda y Colección

- **Scouts / Gacha**: pools reales de `master.mdb`, pools permanentes ampliados, intercambio por pity, historial de tiradas, probabilidad personalizable (`gacha_odds.json`) y selección de banners activos (`banner_lineup`).
- **Personajes y Cartas de Soporte**: subir estrellas (uncap), nivel de potencial/talento, limit break, vínculos, archivo de historias, caja de regalos (`Present Box`), tiendas y tienda de Carats (modo instantáneo o recibo).
- **Cartas de soporte personalizadas y packs (`custom_support` / `.umapack`)**.
- **Conciertos (Live Theater), Jukebox, Historias, Galerías, Círculos y Amigos**.

### Panel de Administración UmaPS (`umaps-app.exe`)

- **Instalación y arranque en un clic**: configura entorno Python, certificados TLS, motores Rust, extracción de assets de pista, **Hachimi Edge** y el plugin `hachimi_redirect.dll`.
- **Sincronización segura tras parches de Steam**: detecta cuando Steam actualiza el juego, respalda `SaveData.db`, permite bajar el nuevo `master.mdb` y assets oficiales, y restaura tu cuenta y la redirección automáticamente.
- **Gestión completa de cuentas**: editar Carats, monedas, ítems, personajes, cartas de soporte, veteranas, perfil y exportar/importar partidas.
- **Ajustes de pruebas (`client_config.json`)**: probabilidad forzada de SSR (`force_ssr_rate`), tasa de fallo de entrenamiento (`force_failure_rate`), multiplicadores de ganancia/vínculo/pistas, recuperación de TP/RP y control de `servertime`.

---

## Requisitos

- **Windows 10 u 11**.
- **Umamusume: Pretty Derby** instalado en **Steam** (Global y/o JP) y abierto al menos una vez para descargar `Persistent/master/master.mdb`.
- **Python 3.11+** y conexión a Internet (para la primera instalación de dependencias y Hachimi Edge).

---

## Inicio rápido

1. Descarga **umaps-app.exe** desde [Releases](https://github.com/jhon1466/UmaServer/releases/latest) y ábrelo.
2. En **Servidor y juego**, elige tu región (**Global** o **JP**) y pulsa **Instalar y arrancar**.
   - La primera ejecución descarga/prepara el servidor, extrae los circuitos desde tu instalación de Steam e instala `hachimi_redirect.dll`.
3. Abre **Panel de administración** para gestionar tu cuenta, banners, eventos o ajustes del servidor.
4. Inicia el juego desde Steam o desde el botón **Jugar Umamusume** de la aplicación.

> **Puertos por defecto**: Global usa HTTPS `8443` (Panel `http://localhost:8189`) y JP usa HTTPS `8444` (Panel `http://localhost:8190`).

---

## Compilar la aplicación de escritorio (`umaps-app.exe`)

En la carpeta `umaps-app`:

```bash
npm ci
npm run tauri:build
```

El ejecutable se genera en `umaps-app/src-tauri/target/release/umaps-app.exe`.
