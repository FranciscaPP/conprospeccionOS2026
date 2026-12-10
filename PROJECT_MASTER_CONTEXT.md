# Contexto maestro del proyecto

Fecha de referencia: 2026-06-27

Este documento define la fuente oficial de verdad tecnica del repositorio Conprospeccion OS2026.

**Fuente unica.** Este es el documento que cualquier IA o persona nueva debe
leer primero. `CLAUDE.md` (lo lee Claude) y `AGENTS.md` (lo leen Codex,
Cursor y otras IA) solo apuntan aqui; no duplican contenido. Si algo cambia
(mapa, alcance, reglas, deploy), se actualiza **aqui** y en ningun otro lado,
para que nunca haya dos versiones distintas.

## Producto oficial

La aplicacion oficial actual es Streamlit.

- Entrada principal: `dashboard/app.py`
- Panel maestro interno: `dashboard/pages/1_Seguimiento_Reuniones.py`
- URL publica Streamlit oficial: `https://conprospeccion-os2026.streamlit.app/Seguimiento_Reuniones`
- URL local esperada: `http://localhost:8502/Seguimiento_Reuniones`

Streamlit es la unica implementacion. No usar React, Next.js, Vercel ni Netlify como base tecnica salvo instruccion explicita.

## Alcance activo

El trabajo ordinario debe limitarse a:

- `dashboard/`
- `shared/`
- `sync/`
- `supabase/`
- `mvp_setup/`
- `tests/`
- `docs/`

Limpieza 2026-07-03: `archive/`, `mockups/`, `scripts/` y todas las
paginas de portal cliente y Tiresias fueron eliminadas del repo. Los
portales cliente se reconstruiran desde cero a partir del panel interno.

Portal cliente GBS reconstruido (2026-07-15): `dashboard/pages/12_GBS.py`
(URL publica `conprospeccion-os2026.streamlit.app/GBS`)
+ `dashboard/client_meeting_portal.py` (componente reutilizable). Reutiliza la
estructura del panel interno; el cliente solo confirma o solicita revision (con
motivo: ICP / BANT / ICP+BANT, comentario obligatorio y evidencia opcional).
Login por `portal_auth.require_auth_client("gbs")`. Etapa/CP/Estado Final son
solo lectura; sin columnas Cliente/SDR. Los demas portales se haran igual.

Portal cliente Balia (2026-10-15): `dashboard/pages/23_Balia_Validacion_Reuniones.py`
(URL publica `conprospeccion-os2026.streamlit.app/Balia_Validacion_Reuniones`),
mismo componente y formato que BambuTech. Login `require_auth_client("balia")`,
usuario `BALIA` (sin distinguir mayusculas), clave en `PORTAL_PASSWORD_BALIA`
(fallback en codigo). El nombre del cliente es **Balia** (con B), no "Valia".

## Mapa del proyecto

Estructura para orientarse rapido (cualquier IA o persona nueva la lee y
entiende el repo sin explorar archivo por archivo):

- `dashboard/` — App Streamlit (el producto). `app.py` es la entrada.
  - `dashboard/pages/` — Paginas del panel. La principal es
    `1_Seguimiento_Reuniones.py` (panel maestro interno). Tambien:
    `2_Clientes.py`, `3_Work_and_Project_Management.py`, `9_SDRs.py`, `16_Client_Setup_OS.py`,
    `19_BambuTech_Intelligence_Insight.py` (referencia),
    `20_GBS_Intelligence_Insight.py`.
  - `master_auth.py`, `portal_auth.py` — Login / autenticacion.
  - `meeting_component.py`, `meeting_shared.py` — UI y logica de la tabla
    de reuniones.
- `shared/` — Codigo reutilizable. Clave: `validacion.py` (los 7 estados
  oficiales de una reunion), `seguimiento.py`, `meeting_scope.py`,
  `config.py`, `cp_design.py` (design system carbon + dorado), `metas.py`,
  `planes.py`.
- `sync/` — Sincronizacion de datos hacia Supabase (`scripts/`,
  `migrations/`, `queries/`) + CI.
- `alicia/` — Servicio backend (no toca el dashboard) que gestiona **respuestas
  de campanias Snov.io desde Telegram**. Detecta respuestas reales de prospectos
  en las casillas (Gmail API), avisa a Telegram con una tarjeta por respuesta y
  permite **responder desde Telegram con aprobacion**, enviando en el mismo hilo y
  actualizando GoHighLevel. **Doc completa y AI-legible: `alicia/README.md`** (leer
  ahi arquitectura, estado, tablas, secretos, IDs de GHL y pendientes).
  - **Regla de costos:** deteccion/filtrado 100% deterministica, SIN IA. La IA
    (Anthropic) esta apagada por defecto (`ALICIA_AI_ENABLED=false`); solo bajo
    peticion explicita via `alicia/ai.py`. Si dictas el texto, se envia sin IA.
  - **Runtime en produccion (Supabase):** Edge Functions `alicia-poll` (poller
    2x/dia) y `telegram-alicia` (webhook de respuesta), en
    `supabase/functions/`; agendadas con **pg_cron** (12:00 y 17:00 America/Santiago).
    El modulo Python `alicia/` es la referencia + tests (`tests/test_alicia_*`).
  - **Estado:** deteccion + alertas + responder (en `ALICIA_DRY_RUN=true`) y GHL
    conectado ya funcionan. Pendiente: datos de contacto en la tarjeta,
    crear/actualizar contacto + campo "objetivo breve", mover de etapa a pedido,
    proponer horarios de calendario, y activar el envio real.
  - **Tablas** (migracion `sync/supabase/migrations/025_*`): `alicia_accounts`,
    `alicia_email_threads`, `alicia_processed_messages`, `alicia_telegram_links`,
    `alicia_actions_log`, `alicia_runs`, `alicia_secrets` (almacen de secretos,
    solo service_role). Escala a 25+ casillas por configuracion, sin codigo nuevo.
  - **Secretos:** solo en `alicia_secrets` (Supabase) o Secrets; nunca en el repo.
  - **GoHighLevel GBS:** location `u9b8KkJXhM8lqJfzxa7G`, pipeline Sales, calendario
    "Sam Miller - Olivo". MCP de GHL en `.mcp.json` (token por env, no commiteado).
  - **Contexto GBS** (para IA futura): `docs/gbs/`.
- `supabase/` — Base de datos: `migrations/` y `functions/` (edge functions).
- `mvp_setup/` — Modulo de setup / onboarding de clientes (app propia).
- `tests/` — Pruebas (pytest).
- `docs/` — Documentacion funcional (ver el RUNBOOK del panel de reuniones).

## Datos canonicos

GoHighLevel sigue siendo la fuente primaria de datos de reuniones, contactos y agenda.

Supabase es la base operacional usada por la aplicacion:

- `reuniones`: datos canonicos sincronizados desde fuentes externas y campos base de reunion/contacto.
- `seguimiento_reuniones`: decisiones operativas internas, correcciones, evaluaciones, visibilidad y estado administrativo.
- `meeting_status_history`: historial/auditoria de cambios relevantes.

El panel maestro puede completar, corregir y decidir cuando GHL no trae informacion suficiente. Esos cambios deben quedar persistidos y trazables. La sincronizacion futura hacia GHL debe partir de estos mismos campos, no de copias visuales.

### Origen de las reuniones (regla anti-duplicados)

Una reunion se sincroniza **desde el calendario de GHL** (cita). El calendario
es la fuente de verdad. Las oportunidades del pipeline **no** crean reuniones
cuando el contacto ya tiene una cita de calendario; solo se derivan reuniones
desde una oportunidad cuando esa reunion **no existe** como cita de calendario
(respaldo, para no perder reuniones que solo viven en el pipeline).

Motivo: antes se creaban dos filas por reunion (una desde la cita y otra desde
la oportunidad) y aparecian **duplicadas** en el panel. La regla vive en
`sync/scripts/derive_meetings_from_opportunities.py` (omite derivar si el
contacto ya tiene una `ghl_appointment_id` que no empieza con `opportunity:`).

Para ocultar un duplicado ya existente (o cualquier reunion) se usa el flag
`reuniones.excluida = true`; la vista `vw_reuniones_semana` y las paginas de
Intelligence Insight filtran por `excluida = false`. Es reversible.

**Respaldo por calendario (iCal).** Cuando GHL esta caido o intermitente, el
sync lee el feed iCal publico de cada cliente (`sync/scripts/sync_calendar_ics.py`)
y agrega las reuniones que falten. Los eventos creados por GHL en Google Calendar
llevan en su descripcion el `event_id`, que **es** el `ghl_appointment_id`; por eso
el respaldo importa con ese mismo id y **se fusiona** con GHL (no duplica), y solo
inserta lo que falta. Requisito: el calendario debe estar compartido en publico
como **"Ver todos los detalles"** (no "Solo libre/ocupado"); si esta en modo
ocupado, los eventos no traen `event_id` y no sirven de respaldo (caso Clickie a
la fecha). Feeds configurados en `ICS_URLS` del script (publicos, no secretos).

### Meta de reuniones validas (acumulada)

Regla unica en `shared/metas.py` (`avance_meta`, `avance_acumulado_por_mes`),
que deben usar TODAS las pantallas (panel interno de Seguimiento, portal cliente
de validacion e Intelligence Insight) para mostrar lo mismo:

- **Contrato** (GBS 45, BambuTech 100, Balia 30, Just4U 40, Ecosmart 30): el avance
  ACUMULA todas las validas de todos los meses hacia la meta total. Las validas
  de junio siguen contando en julio, agosto, etc.
- **Mensual** (Clickie 6): solo cuenta las validas del mes en curso; reinicia
  cada mes.

Solo cuentan reuniones de **calendario/agenda** (no oportunidades de pipeline) y
no excluidas.

## Acceso vigente

Usuarios del panel interno (login master en `dashboard/master_auth.py`):

- **Francisca** — acceso completo a todos los modulos internos.
- **Nora** — acceso restringido: solo el panel **Seguimiento Reuniones**
  (`dashboard/pages/1_Seguimiento_Reuniones.py`). El resto de las paginas se
  ocultan del menu y el acceso directo por URL redirige a Seguimiento.

La restriccion por usuario se define en `_RESTRICTED_PAGES` dentro de
`dashboard/master_auth.py`. La contraseña de Nora tiene fallback en codigo y se
puede rotar con `MASTER_PASSWORD_NORA` en secrets/.env.

Dentro de Seguimiento Reuniones, Francisca y Nora tienen las mismas capacidades:

- ver todas las reuniones;
- editar Etapa Agenda;
- editar Evaluacion CP;
- completar ICP y BANT;
- escribir informacion para reunion;
- agregar justificacion y evidencia;
- cambiar SDR asignada;
- responder solicitudes de revision;
- consultar historial;
- cerrar Estado Final.

Los portales de clientes son paneles separados por cliente. No son vistas por rol interno.

## Despliegue y ramas

La rama de trabajo oficial es `main`.

Repositorio oficial unico:

- `FranciscaPP/conprospeccionOS2026`
- Rama: `main`

Estado verificado en Streamlit Cloud al 2026-06-27:

- App publica oficial: `https://conprospeccion-os2026.streamlit.app`
- Repository configurado: `franciscapp/conprospeccionOS2026`
- Branch configurada: `main`
- Main file path: `dashboard/app.py`

La app publica oficial ya despliega desde el repo oficial `FranciscaPP/conprospeccionOS2026`.

Regla practica:

1. Desarrollar y commitear en `main`.
2. Publicar a `origin main`.

No desarrollar directamente en `master`.

## Bot operativo Equipo Alicia

- Unico bot autorizado para seguimiento SDR: `@equipo_alicia_bot`, validado por
  `getMe`; salida exclusiva a `TELEGRAM_SDR_CHAT_ID`.
- SDR operativa: Nora. Unidades reportadas: BAMBU TECH, GBS, BALIA, OmniPayments y
  Conprospección. OmniPayments usa una subcuenta GHL independiente y se muestra en
  color naranjo; no tiene bloque horario asignado y su actividad se atribuye por el
  usuario GHL de Nora. Conprospección comparte la subcuenta GHL de BALIA, pero se
  atribuye por el usuario de Nora en `assignedTo`, `userId` y `assignedUserId`.
- `sync/scripts/report_sdr_telegram.py --operational` genera el reporte horario;
  a las 20:00 agrega cierre y grafico, y el viernes agrega resumen semanal.
- El monitor de reuniones cada 5 minutos fue eliminado. No recrearlo.
- El reporte se envía como exactamente dos imágenes PNG tabulares de 1200 px
  para BAMBU TECH, GBS, BALIA, OmniPayments, Conprospección y TOTAL. Separa tareas del día anterior y
  de hoy; Avance usa el universo combinado y muestra cantidad más porcentaje.
- La jornada oficial es 09:00–20:00 Chile, con almuerzo 16:00–17:00. Las tablas
  principales de llamadas incluyen solo esa jornada; antes de las 09:00,
  almuerzo y después de las 20:00 se informan aparte y no reducen el tiempo sin
  trabajar. Una llamada contestada dura mas de 20 segundos; 20 segundos exactos
  cuenta como sin contestar.
- El Resumen final no muestra horas teóricas ni "sin trabajar". Presenta gestión de
  llamadas (tiempo telefónico registrado), gestión de correos (cantidad de envíos
  manuales desde GHL, a 40 segundos por correo) y tiempo total de gestión como suma de
  ambos. Los bloques quedan solo para adherencia y las tablas de fuera de horario.
- Correos y WhatsApp se miden por conversación: pendiente del día anterior, hoy,
  total, enviados desde plataforma, respondidos manualmente y sin responder. La
  gestión de correos acredita 40 segundos por cada envío manual (`app` o `bulk_actions`);
  los workflows no acreditan gestión. BAMBU TECH obtiene WhatsApp desde GHL. GBS y BALIA muestran
  N/D mientras no existan cifras manuales verificadas.
- Seguimientos: para cada cliente, el reporte cuenta contactos cuyo `STATUS PROSPECTO`
  es Información adicional o Coordinando reunión y usa `lastActivity` de GHL como
  última gestión registrada. Muestra total, hasta 3 días y alertas acumuladas de más
  de 3, más de 6 y más de 14 días; también explicita registros sin fecha. Respeta la
  atribución por usuario de Conprospección y OmniPayments.
- Tareas futuras: solo el último reporte del día agrega una tabla por cliente con
  pendientes actuales y tareas abiertas de cada día restante hasta el viernes de la
  misma semana. No incluye tareas completadas ni fechas de la semana siguiente.
- `sync/scripts/report_sdr_bot.py` responde consultas solo en
  `TELEGRAM_SDR_CHAT_ID`, reutilizando las mismas metricas del reporte.
- La ejecucion permanente vive en GitHub Actions
  (`.github/workflows/equipo-alicia-cloud.yml`): usa disparadores UTC explicitos
  para horario de verano e invierno, y un
  gate con `America/Santiago` entrega un reporte de lunes a viernes, cada hora
  desde las 09:00 hasta las 22:00 Chile. Sábados y domingos no se envía. El cron cubre ambas
  diferencias UTC y Python conserva la hora local correcta. La idempotencia se
  controla mediante `sdr_report_deliveries`.
- Las consultas 24/7 ingresan por la Edge Function de Supabase
  `equipo-alicia-webhook`; solo acepta el secreto de webhook y
  `TELEGRAM_SDR_CHAT_ID`, encola el `update_id` y dispara una ejecucion individual
  de GitHub. La respuesta sigue usando las mismas metricas Python del reporte.
- `sdr_report_deliveries` y sus RPC evitan duplicados y permiten reanudar un
  envio parcial. La migracion de control fue instalada en produccion el
  2026-11-03. `sdr_bot_queries` sigue reservado para consultas.
- Estado verificado 2026-10-29: GitHub Actions ejecuto el reporte desde `main`
  con el PC local fuera del flujo, genero y envio las dos imagenes a
  `@equipo_alicia_bot`. `SDR_Telegram_Hourly` queda deshabilitada para evitar
  duplicados; conserva sus siete disparadores como respaldo manual. En ese
  momento el envio cloud usaba el fallback porque la RPC aun no estaba instalada.
- Incidente 2026-11-03: GitHub omitio despertares horarios completos y no hubo
  reportes el lunes 2. Se instalo la RPC de idempotencia y se aumento el cron a
  cuatro oportunidades por hora para tolerar retrasos u omisiones del scheduler.
- Incidente 2026-11-05: el cron frecuente siguio siendo omitido por GitHub. Se
  reemplazo por eventos cron explicitos solo para las horas UTC que pueden
  corresponder a los cortes Chile en UTC-3 o UTC-4; Python conserva el
  gate local y descarta el evento de la zona horaria inactiva.
- Incidente 2026-11-09: el corte de las 18:00 no habia salido a las 18:08 porque
  el unico despertar estaba programado a los :17. Se agrego un intento principal
  a la hora exacta y se conservaron los disparadores explicitos de los :17 como
  respaldo. La claim atomica de `sdr_report_deliveries` impide duplicados si
  ambos intentos se ejecutan.
- No modificar ni reutilizar los bots de clientes ni el bot separado de reuniones.

Estado 2026-07-03: la app antigua `conprospeccion-os.streamlit.app` fue
eliminada. Los repos historicos y los proyectos de Vercel quedaron
marcados para eliminacion manual por Francisca.

Vercel fue eliminado del producto por completo. No agregar `vercel.json`,
`package.json`, Next.js ni configuracion React por ningun motivo.

## Regla de paginas Streamlit

No dejar POCs, backups ni experimentos dentro de `dashboard/pages`. Streamlit
puede convertir esos archivos en paginas visibles.

## Documentacion relacionada

Indice de todos los documentos del repo. Antes de cambios amplios, leer los
marcados con (*).

- `ACTIVE_WORKSPACE.md` (*): estado operativo actual del workspace.
- `docs/SEGUIMIENTO_REUNIONES_RUNBOOK.md` (*): reglas funcionales, UI/UX, persistencia y deploy del panel de reuniones.
- `CONPROSPECCION_OS_RULEBOOK.md` (*): reglas generales de autoridad de Conprospeccion y portal cliente.
- `AGENTS.md`: puerta de entrada para Codex, Cursor y otras IA (apunta a este documento).
- `CLAUDE.md`: puerta de entrada para Claude (apunta a este documento).
- `AUDIT_REPORT.md`: informe historico de la auditoria 2026-07-03 (memoria, no reglas vigentes).
- `RLS_AUDIT.md`: informe de seguridad sobre RLS de Supabase (diagnostico y plan; no son reglas vigentes).

> Los informes (`AUDIT_REPORT.md`, `RLS_AUDIT.md`) son fotos de un momento
> para consulta. No definen reglas: las reglas vivas estan en este maestro y
> en los documentos marcados con (*).
