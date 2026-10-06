# INFORME TÉCNICO - CUARTO ENTREGABLE 2026

---

**Proyecto:** Servicio de Registro de Predios en la Plataforma de Catastro Fiscal
**Orden de Servicio:** N° 0000153-2026
**Fecha:** 22 de julio de 2026
**Actividades:**
- a) Revisar y adecuar los procesos operativos y mecanismos de gestión de la información de la Plataforma, en función de los requerimientos de mejora identificados.
- b) Analizar y ajustar los flujos operativos, validaciones y reglas de negocio asociadas a los módulos Gestor de Predios y Gestor Cartográfico, en coordinación con el equipo de la DPDFFS, garantizando su coherencia e integración con los procesos existentes.

---

## 1. Introducción

El presente informe técnico corresponde al **cuarto entregable** del servicio de consultoría denominado "Servicio de registro de predios en la Plataforma de Catastro Fiscal", contratado por el Ministerio de Economía y Finanzas (MEF) a través de la Dirección de Política de Descentralización Fiscal y Finanzas Subnacionales (DPDFFS).

Este informe tiene por objeto dar cumplimiento a las actividades de **revisión y adecuación de procesos operativos y mecanismos de gestión de la información**, así como el **análisis y ajuste de flujos operativos, validaciones y reglas de negocio** en los módulos de Registro de Predios (urbano y rural) y Mantenimiento de Predios (Gestor Cartográfico).

El análisis se realizó mediante revisión del código fuente backend (Django 3.2.19), frontend (Angular 17), endpoints API REST, y revisión de los cambios implementados en la rama `mergetestmef` durante el período abril-julio 2026.

---

## 2. Objetivos

### 2.1. General

Revisar, analizar y documentar los cambios y adecuaciones realizados en los módulos de Registro de Predios Urbanos, Predios Rurales y Mantenimiento de Predios, identificando las mejoras en flujos operativos, validaciones y reglas de negocio.

### 2.2. Específicos

- Documentar el flujo de registro de predios urbanos y los cambios implementados.
- Documentar el flujo de registro de predios rurales y las diferencias con el flujo urbano.
- Analizar los ajustes en el Gestor Cartográfico (Mantenimiento de Predios).
- Mapear las reglas de negocio actualizadas y sus impactos.
- Documentar la integración entre los módulos de Registro y Mantenimiento.

---

## 3. Alcance y Limitaciones

### 3.1. Componentes Incluidos

| Componente | Tecnología | Descripción |
|------------|------------|-------------|
| Backend API | Django 3.2.19 + DRF | API REST con JWT, camelCase |
| Frontend SPA | Angular 17 + Material | Aplicación de escritorio |
| Base de datos | SQL Server | mssql-django + ODBC Driver 17 |
| Módulo registro urbano | `apps.lands.views.registro` | Creación/edición de predios urbanos |
| Módulo registro rural | `apps.lands.views.registro` | Creación/edición de predios rurales |
| Módulo mantenimiento | `apps.maintenance` | Gestor Cartográfico |

---

## 4. Principales Productos

| N° | Producto | Inicio | Fin |
|----|----------|--------|-----|
| 1 | Informe técnico de revisión de procesos operativos y análisis de flujos en Registro de Predios Urbanos, Rurales y Mantenimiento | 01/07/2026 | 22/07/2026 |

---

## 5. Desarrollo de Actividades

### 5.1. Actividad a): Revisión y Adecuación de Procesos Operativos y Mecanismos de Gestión de la Información

#### 5.1.1. Cambios Realizados en los Módulos de Predios

Durante el período abril-julio 2026 se implementaron adecuaciones significativas en los módulos de registro y mantenimiento de predios. A continuación se describen los cambios más relevantes:

**A) Adecuaciones en Registro de Predios Urbanos**

| Adecuación | Descripción | Componente |
|------------|-------------|------------|
| Sincronización ArcGIS FeatureServer | Se implementó el envío automático de predios urbanos al FeatureServer de ArcGIS al momento de su creación, mapeando campos como UBIGEO, COD_CPU, NOM_VIA, TIP_VIA, entre otros | Backend - `arcgis_sync_service.py` |
| CPU fuera de cartografía | Se corrigió la generación de CPU para predios fuera de cartografía, implementando el uso de `RangosCpu.ran_ini_fc` como punto de partida para la numeración | Backend - `create_land.py` |
| `rang_cpu` opcional | Se modificó el serializer para permitir que el campo `rang_cpu` sea vacío o nulo, otorgando flexibilidad en la carga de datos | Backend - `serializers.py` |
| Inicialización de `cod_ui` | Se estableció que el contador `cod_ui` siempre inicie en 1 para predios fuera de cartografía, garantizando consistencia en la numeración | Backend - `create_land.py` |
| Validación de partida registral | Se ajustó la validación de partida registral duplicada para que solo aplique cuando el tipo de documento es partida registral (`resolution_type_id=1`), excluyendo otros tipos de documento | Backend - `create_land.py` |

**B) Adecuaciones en Registro de Predios Rurales**

| Adecuación | Descripción | Componente |
|------------|-------------|------------|
| Exención de partida registral | Se implementó la permitir el registro de predios rurales sin requerir validación de partida registral duplicada, dado que los predios rurales no manejan este tipo de documentación | Backend - `serializers.py` |
| Modelo AbstractAudit para aranceles rurales | Se implementó el modelo `PredioArancelRural` con herencia de `AbstractAudit` para auditoría de creación y edición, junto con los catálogos de región, grupo de tierra y calidad agronómica | Backend - `models.py`, `serializers.py` |
| Campos adicionales en serializer ligero | Se agregaron los campos `type_street_name`, `direccion_referencial`, `latitude` y `longitude` al `LandBasicListSerializer` para enriquecer la información en listados de predios rurales | Backend - `serializers.py` |
| Endpoint de consulta de grupo tierra | Se implementó el endpoint `grupo-tierra-por-ubigeo-region` para consultar los grupos de tierra válidos por ubigeo y región, facilitando el cascadeo de selección en el formulario rural | Backend - `views/referencia.py` |

**C) Adecuaciones en Mantenimiento de Predios**

| Adecuación | Descripción | Componente |
|------------|-------------|------------|
| Corrección de `rang_cpu` en mantenimiento | Se ajustó el `LandSaveSerializer` utilizado en el módulo de mantenimiento para permitir `rang_cpu` vacío o nulo, alineándolo con el comportamiento del módulo de registro | Backend - `maintenance/serializers.py` |
| Corrección de mapeo de resultados | Se corrigió la función `map_result_to_land` en la vista de mantenimiento para确保 el mapeo correcto de campos entre el formulario de resultados y el modelo Land | Backend - `maintenance/views.py` |
| Validación de partida registral en frontend | Se implementó la validación de partida registral en el formulario de mantenimiento (`land-maintenance-form`), permitiendo verificar la unicidad de partidas entre sub-predios antes de guardar | Frontend - `land-maintenance-form.component.ts` |
| Corrección de imports y tipado | Se corrigieron imports rotos en los interfaces y modelos del módulo de mantenimiento, además de corregir el typo `rangCup` a `rangCpu` en toda la cadena de tipos | Frontend - `land.interface.ts`, `result.interface.ts` |

**D) Adecuaciones Transversales**

| Adecuación | Descripción | Componente |
|------------|-------------|------------|
| Renombramiento de modelo propietario | Se renombró el modelo `LandOwner` a `Owner` en todo el sistema, incluyendo migración de base de datos, para mejorar la consistencia de nombres en el dominio | Backend - 28 archivos, migración 0102 |
| Modularización de vistas | Se reorganizaron las vistas del módulo de lands en subdirectorios (`views/registro.py`, `views/consulta.py`, `views/referencia.py`, `views/sincronizacion.py`), mejorando la mantenibilidad del código | Backend - `apps/lands/views/` |
| CRUD de declaración jurada | Se implementó el endpoint de declaración jurada como `ModelViewSet` con operaciones CRUD completas (list, retrieve, create, update, partial_update, destroy) | Backend - `views/consulta.py` |
| Nuevos endpoints de registro y consulta | Se adicionaron endpoints para carga masiva, predios por propietario, propietarios por predio, y búsqueda de propietarios por DNI/código | Backend - `views/registro.py` |

#### 5.1.2. Nuevo Flujo de Registro de Predio Urbano

**A) Diagrama de Flujo - Registro Urbano**

```
┌─────────────────────────────────────────────────────────────────────┐
│              NUEVO FLUJO DE REGISTRO PREDIO URBANO                  │
└─────────────────────────────────────────────────────────────────────┘

FRONTEND (Angular 17)
│
├─1. Búsqueda de Propietario
│   ├── Input: código de propietario
│   ├── GET /registro/propietarios/buscar/?code=
│   ├── Si NO encontrado → IntegrationService.getLandOwnerNSRTM()
│   └── POST /registro/propietarios/ (auto-crear desde SRTM)
│
├─2. Selección Tipo de Predio = URBANO (tipo_predio=1)
│
├─3. Formulario Urbano (formUrbano) - 50+ campos
│   ├── resolutionType (required)
│   ├── resolutionDocument: maxLength(9), pattern alfanumérico
│   │   └── Si resolutionType=1 (partida): valida unicidad en backend
│   ├── longitude (required)
│   ├── uu_type, street_type, street_name (búsqueda dinámica)
│   ├── habilitacion_name (autocompletado desde UnidadUrbana)
│   ├── urban_mza, urban_lot_number, municipal_number
│   └── Aranceles: año → calzada → ancho → servicios → valor
│
├─4. Validación de Aranceles Urbanos
│   ├── GET /referencia/valor-arancel/?ubigeo=&tipoCalzada=&anchoVia=&servicio__luz=&servicio__agua=&servicio__desague=&anio=
│   └── Validación: cada año >= año anterior
│
└─5. Guardado
    ├── Validar formulario completo
    ├── [sin cartografía] Crear GIS ubicacion → UbicacionGisService
    ├── [nueva vía] Crear vía → ViaService (código automático NNNNP)
    ├── [nueva UU] Crear habilitación → UnidadUrbanaService (código NNNP)
    └── POST /registro/predios/

BACKEND (Django 3.2.19)
│
├─6. LandSaveSerializer.create()
│   ├── Validar partida registral duplicada
│   │   └── SOLO si resolution_type_id = 1 (partida registral)
│   │       → CreateLandService.existe_partida()
│   │       → Excluye otros tipos de documento de esta validación
│   │
│   ├── Generar CPU: CreateLandService.crear_cpu()
│   │   ├── [Dentro cartografía] en_cartografia=1:
│   │   │   ├── Usar rang_cpu existente
│   │   │   ├── Buscar predios mismos rang_cpu
│   │   │   └── cod_ui = max(cod_ui) + 1
│   │   │
│   │   └── [Fuera cartografía] en_cartografia=0:
│   │       ├── Usar RangosCpu.ran_ini_fc como punto de partida
│   │       ├── Buscar max_rang_cpu de predios fuera de cartografía
│   │       ├── Si ran_ini_fc > max_rang_cpu → usar ran_ini_fc
│   │       ├── Si cod_ui llega a 9999 → incrementar rang_cpu
│   │       └── cod_ui inicia en 1 siempre
│   │
│   ├── Generar código verificador (mod-11)
│   │   └── generar_codigo_verificador(rang_cpu, cod_ui)
│   │       Factores: [2,3,4,5,6,7,2,3,4,5,6,7]
│   │
│   ├── Crear registro Land (PREDIO)
│   ├── Crear relación LandOwnerDetail (PREDIO_PROPIETARIO)
│   ├── Crear PredioArancel (si se proporcionan aranceles)
│   │
│   ├── Enviar a ArcGIS FeatureServer
│   │   ├── Solo si HABILITAR_ENVIO_ARCGIS=true
│   │   ├── Solo para predios urbanos (tipo_predio != 2)
│   │   └── POST a {host}{feature_path}/addFeatures
│   │       Campos mapeados: UBIGEO, COD_CPU, NOM_VIA, TIP_VIA, etc.
│   │
│   └── Registrar HistoricalRecord
```

**B) Cambios Implementados en el Flujo Urbano**

| Aspecto | Antes | Después | Mejora |
|---------|-------|---------|--------|
| Validación partida | Todos los tipos de documento | Solo `resolution_type_id=1` | Permite otros tipos sin restricción |
| CPU fuera de cartografía | Sin `ran_ini_fc` | Usa `ran_ini_fc` como base | Generación correcta de CPU |
| `rang_cpu` requerido | Siempre requerido | Opcional (null/blank permitido) | Flexibilidad |
| `cod_ui` inicial | Variable | Siempre inicia en 1 | Consistencia |
| Sincronización ArcGIS | No existía | Envío automático | Integración cartográfica |
| Código verificador | No existía | Mod-11 implementado | Seguridad del CPU |

**C) Validaciones Implementadas en Registro de Predios Urbanos**

Las validaciones se implementan en dos niveles: **Frontend** (Angular) y **Backend** (Django REST Framework), garantizando integridad de datos en cada capa.

**1. Validaciones en Frontend (`land-create-and-edit.component.ts`):**

| Campo | Validadores | Descripción |
|-------|-------------|-------------|
| `resolutionType` | `Validators.required` | Tipo de documento resolución obligatorio |
| `resolutionDocument` | `Validators.required`, `noWhitespaceValidator` | Documento resolución obligatorio, sin espacios |
| `resolutionDocument` (si type=1) | `Validators.maxLength(9)`, `Validators.pattern('^[a-zA-Z0-9]*$')` | Para partida registral: máximo 9 caracteres alfanuméricos |
| `longitude` | `Validators.required` | Coordenada X obligatoria |
| `latitude` | `Validators.required` | Coordenada Y obligatoria |
| `ubigeo` | `Validators.required` | Código ubigeo obligatorio |
| `owner` | `Validators.required` | Propietario obligatorio |
| `source` | `Validators.required` | Origen del registro obligatorio |
| `tipoPredio` | `Validators.required` | Tipo de predio (urbano/rural) obligatorio |
| `cboTipoPredio` | `Validators.required` | Combo tipo predio obligatorio |
| `idNum` | `Validators.required` (condicional) | Numeración requerida si existen opciones |

**Validación dinámica de `resolutionDocument`:**
```typescript
// Cuando resolutionType = 1 (Partida Registral):
control?.setValidators([
    this.noWhitespaceValidator,
    Validators.required,
    Validators.maxLength(9),
    Validators.pattern('^[a-zA-Z0-9]*$')  // Solo alfanumérico
]);

// Para otros tipos de documento:
control?.setValidators([
    Validators.required,
    this.noWhitespaceValidator
]);
```

**2. Validaciones en Backend (`LandSaveSerializer`):**

| Validación | Ubicación | Regla | Mensaje Error |
|------------|-----------|-------|---------------|
| `rang_cpu` vacío | `validate()` | Convierte `''` o `None` a `None` | - |
| Dentro cartografía + `rang_cpu` | `create()` | `en_cartografia=1` → `rang_cpu` requerido | "Si el predio esta dentro de la cartografia es necesario que envie el rangoCpu" |
| Dentro cartografía + `id_ubicacion` | `create()` | `en_cartografia=1` → `id_ubicacion` requerido | "Si el predio esta dentro de la cartografia es necesario que envie el idUbicacion" |
| Partida registral duplicada | `create()` | Solo `resolution_type_id=1` | "Ya existe un predio registrado con esta partida registral {doc}" |
| Campos inmutables | `update()` | 7 campos no modificables | 'El campo "{label}" no puede ser modificado una vez registrado.' |
| Propietario inmutable | `update()` | Owner no modificable | "El propietario (owner) no puede ser modificado." |

**Campos inmutables en actualización:**
```python
restricted_fields = {
    'resolution_document': 'Documento de Resolución/Partida',
    'ubigeo': 'Ubigeo',
    'rang_cpu': 'Rango CPU',
    'cod_ui': 'Código UI',
    'cod_ver': 'Código Verificador',
    'cup': 'CUP',
    'en_cartografia': 'Estado de Cartografía'
}
```

**3. Validaciones en `CreateLandService`:**

| Método | Validación | Descripción |
|--------|------------|-------------|
| `existe_partida()` | Solo `resolution_type_id=1` | Verifica unicidad de partida registral por ubigeo |
| `existe_partida()` | Excluye CUP actual | En actualización, excluye el propio predio |
| `crear_cpu()` | Dentro cartografía | Usa `rang_cpu` existente + `cod_ui` incremental |
| `crear_cpu()` | Fuera cartografía | Usa `RangosCpu.ran_ini_fc` como base |
| `crear_cpu()` | Límite `cod_ui` | Si `cod_ui=9999` → incrementa `rang_cpu` |
| `generar_codigo_verificador()` | Mod-11 | Factores [2,3,4,5,6,7] repetidos, validación checksum |

**4. Validaciones en Frontend (Mantenimiento):**

| Validación | Componente | Descripción |
|------------|------------|-------------|
| `validarPartidaLocal` | `land-maintenance-form.component.ts` | Valida unicidad de partida entre sub-predios |
| `mutuallyExclusiveLotsValidator` | `land-maintenance-form.component.ts` | Lote y sub-lote mutuamente excluyentes |
| `cpmValidator` | `land-maintenance-form.component.ts` | CPM del sub-lote diferente al padre |

**5) Resumen de Cambios Recientes (Commits):**

| Commit | Cambio | Impacto |
|--------|--------|---------|
| `6d4e942` | `existe_partida()` solo valida cuando `resolution_type_id=1` | Permite otros tipos de documento sin restricción |
| `69416e4` | `crear_cpu()` usa `ran_ini_fc` para fuera de cartografía + `cod_ui` inicia en 1 | Generación correcta de CPU |
| `472c787` | `rang_cpu` opcional en `LandSaveSerializer` | Flexibilidad en carga de datos |
| `69416e4` | Campos inmutables comparación normalizada (`None` vs `''`) | Corrección de bugs en actualización |

**C) Reglas de Negocio - Predio Urbano**

| N° | Regla | Implementación | Estado |
|----|-------|----------------|--------|
| 1 | Partida registral única por ubigeo | `CreateLandService.existe_partida()` | ✅ (solo para `resolution_type_id=1`) |
| 2 | Dentro cartografía requiere `rang_cpu` | Validación en `LandSaveSerializer` | ✅ |
| 3 | Dentro cartografía requiere `id_ubicacion` | Validación en `LandSaveSerializer` | ✅ |
| 4 | CPU formato `RRRRRRRR-UUUU-V` | `CreateLandService.crear_cpu()` | ✅ |
| 5 | Código verificador mod-11 | `generar_codigo_verificador()` | ✅ |
| 6 | Predio urbano se envía a ArcGIS | `ArcGISService.send()` | ✅ (si habilitado) |
| 7 | Aranceles reemplazan en PATCH | `pop('aranceles', None)` | ✅ |
| 8 | Campos inmutables post-creación | `resolution_document`, `ubigeo`, `cup`, etc. | ✅ |
| 9 | Propietario inmutable | `update()` valida owner | ✅ |
| 10 | Partida registral: max 9 chars alfanuméricos | Frontend `Validators.pattern` | ✅ |
| 11 | Validación dinámica por tipo documento | Frontend `valueChanges` | ✅ |

#### 5.1.3. Nuevo Flujo de Registro de Predio Rural

**A) Diagrama de Flujo - Registro Rural**

```
┌─────────────────────────────────────────────────────────────────────┐
│              NUEVO FLUJO DE REGISTRO PREDIO RURAL                   │
└─────────────────────────────────────────────────────────────────────┘

FRONTEND (Angular 17)
│
├─1. Búsqueda de Propietario (mismo que urbano)
│
├─2. Selección Tipo de Predio = RURAL (tipo_predio=2)
│
├─3. Formulario Rural (formRural) - 15 campos
│   ├── codigoCatastral (required)
│   ├── nombrePredio (required)
│   ├── tipoPredioRustico (required) → FK MasterClasePredioRustico
│   ├── tipoUnidadTerritorial (required) → FK MasterTipoUnidadTerritorial
│   ├── tipoComunidad (required) → FK MasterTipoComunidad
│   ├── tipoLugar (required) → FK MasterTipoLugar
│   ├── tipoViaReferencial (required) → FK MasterTipoViaReferencial
│   ├── region (cascada desde ubigeo)
│   │   └── GET /referencia/valor-arancel-rural/regiones-por-ubigeo/{ubigeo}/
│   ├── sector (required)
│   ├── direccionReferencial (required)
│   ├── latitude (required)
│   └── longitude (required)
│
├─4. Validación de Aranceles Rurales
│   ├── Región: GET /referencia/valor-arancel-rural/regiones-por-ubigeo/{ubigeo}/
│   ├── Grupo tierra: GET /referencia/valor-arancel-rural/grupo-tierra-por-ubigeo-region/{ubigeo}/{region}/
│   ├── Calidad agronómica: filtro por región + grupo
│   ├── Valor: GET /referencia/valor-arancel-rural/?ubigeo=&anio=&grupoTierra=&calidad=
│   └── Validación: cada año >= año anterior
│
└─5. Guardado
    ├── Validar formulario completo
    └── POST /registro/predios/

BACKEND (Django 3.2.19)
│
├─6. LandSaveSerializer.create()
│   ├── NO valida partida registral duplicada
│   │   └── Razón: predios rurales no tienen partida registral
│   │
│   ├── Generar CPU: CreateLandService.crear_cpu()
│   │   └── Misma lógica que urbano pero sin rang_cpu
│   │       → cod_ui inicia en 1
│   │       → usa ran_ini_fc si existe
│   │
│   ├── Generar código verificador (mod-11)
│   ├── Crear registro Land (PREDIO)
│   ├── Crear relación LandOwnerDetail (PREDIO_PROPIETARIO)
│   ├── Crear PredioArancelRural (si se proporcionan aranceles)
│   │   ├── region (FK→MasterRegion) - PROTECT
│   │   ├── grupo_tierra (FK→MasterGrupoTierraRural) - PROTECT
│   │   ├── calidad (FK→MasterCalidadAgronomica) - PROTECT
│   │   └── valor (Decimal(12,2)) - db_column='valor_arancel'
│   │
│   └── NO se envía a ArcGIS
│       └── Razón: predios rurales excluidos intencionalmente
│           → if not is_rural: arcgis_service.send()
```

**B) Diferencias Clave: Urbano vs Rural**

| Aspecto | Predio Urbano | Predio Rural |
|---------|---------------|--------------|
| `tipo_predio` | 1 | 2 |
| Validación partida registral | Sí (solo `resolution_type_id=1`) | No |
| Campos del formulario | 50+ campos urbanos | 15 campos rurales |
| Aranceles | `PredioArancel` (calzada, ancho, servicios) | `PredioArancelRural` (región, grupo tierra, calidad) |
| Sincronización ArcGIS | Sí (si habilitado) | No |
| `resolution_type` | Requerido (partida, etc.) | Opcional |
| `street_type`, `street_name` | Requeridos | No aplica |
| `uu_type`, `habilitacion_name` | Requeridos | No aplica |
| `region` | No aplica | Requerido (cascada desde ubigeo) |
| `codigo_catastral`, `nombre_predio` | No aplica | Requeridos |
| `tipo_predio_rustico` | No aplica | Requerido |
| `sector`, `direccion_referencial` | No aplica | Requeridos |

**C) Reglas de Negocio - Predio Rural**

| N° | Regla | Implementación | Estado |
|----|-------|----------------|--------|
| 1 | NO valida partida registral duplicada | `existe_partida()` retorna False para rural | ✅ |
| 2 | CPU generado sin rang_cpu explícito | `crear_cpu()` con cod_ui=1 | ✅ |
| 3 | NO se envía a ArcGIS | `if not is_rural: arcgis_service.send()` | ✅ |
| 4 | Aranceles usan región + grupo tierra + calidad | `PredioArancelRuralSaveSerializer` | ✅ |
| 5 | Región obligatoria en aranceles | FK `region` con PROTECT | ✅ |
| 6 | Campos rurales todos requeridos | Validación en frontend `formRural` | ✅ |

**D) Catálogo de Valores Arancelarios Rurales**

| Métrica | Valor |
|---------|-------|
| Total registros | ~51,858 |
| Regiones | 4 (Costa, Sierra, Selva, Lima y Callao) |
| Grupos de tierra | 29 (A_GAS, A_BASP, C_TA, T_E, etc.) |
| Calidades agronómicas | 6 (A_ALTA, A_MEDIA, A_BAJA, C_ALTA, C_MEDIA, C_BAJA) |
| Rango valores | S/. 108.00 - S/. 73,353.00 por hectárea |

**E) Endpoints de Consulta Arancelaria Rural**

| Endpoint | Descripción |
|----------|-------------|
| `GET /referencia/valor-arancel-rural/regiones-por-ubigeo/{ubigeo}/` | Regiones disponibles para un ubigeo |
| `GET /referencia/valor-arancel-rural/grupo-tierra-por-ubigeo-region/{ubigeo}/{region}/` | Grupos de tierra válidos |
| `GET /referencia/valor-arancel-rural/?ubigeo=&anio=&grupoTierra=&calidad=` | Consulta de valor |
| `GET /registro/predios/validar-arancel/` | Validar arancel histórico |

#### 5.1.4. Adecuaciones en los Modelos para Registro de Predios Urbanos

**A) Estructura del Modelo de Herencia (Inheritance)**

El sistema utiliza un diseño de herencia multi-table para modelar los predios, permitiendo que un mismo registro (`Land`) contenga tanto información urbana como rural:

```
┌─────────────────────────────────────────────────────────────────────┐
│                    MODELO LAND (PREDIO)                             │
│                     db_table = 'PREDIO'                             │
└─────────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          │                   │                   │
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   LandBase      │ │  PredioUrbano   │ │  PredioRural    │
│   (Abstract)    │ │   (Abstract)    │ │   (Abstract)    │
├─────────────────┤ ├─────────────────┤ ├─────────────────┤
│ - id            │ │ - cod_uu        │ │ - codigo_catastral│
│ - ubigeo        │ │ - street_type   │ │ - nombre_predio  │
│ - cpm           │ │ - street_name   │ │ - region         │
│ - cup           │ │ - urban_mza     │ │ - sector         │
│ - status        │ │ - urban_lot_num │ │ - tipo_predio_rustico│
│ - tipo_predio   │ │ - municipal_num │ │ - tipo_unidad_territorial│
│ - resolution_*  │ │ - land_area     │ │ - tipo_comunidad  │
│ - en_cartografia│ │ - address (gen) │ │ - tipo_lugar      │
│ - longitude     │ │                 │ │ - tipo_via_referencial│
│ - latitude      │ │                 │ │                   │
└─────────────────┘ └─────────────────┘ └─────────────────┘
```

**B) Modelos de Soporte Urbano (Catálogos)**

Para el registro de predios urbanos, el sistema depende de catálogos que no tienen equivalente en el ámbito rural:

| Modelo | DB Table | Propósito | Uso en Registro Urbano |
|--------|----------|-----------|------------------------|
| `UnidadUrbana` | `UNIDAD_URBANA` | Catálogo de unidades urbanas (habilitaciones) | FK desde `PredioUrbano.cod_uu` |
| `EjeVial` | `EJE_VIAL` | Catálogo de ejes viales | FK desde `PredioUrbano.cod_street` |
| `Arancel` | `ARANCEL` | Arancel histórico por distrito | Validación de aranceles |
| `ValorArancel` | `VALOR_ARANCEL` | Valores arancelarios por características de vía | Cálculo de valor del predio |

**C) ¿Por qué los aranceles urbanos y rurales usan modelos separados?**

| Aspecto | Arancel Urbano | Arancel Rural | Justificación |
|---------|----------------|---------------|---------------|
| **Factores de valoración** | `tipo_calzada`, `ancho_via`, `servicio` | `region`, `grupo_tierra`, `calidad` | Criterios completamente distintos |
| **Modelo catálogo** | `ValorArancel` | `ValorArancelRural` | Tablas maestras diferentes |
| **Modelo predio** | `PredioArancel` | `PredioArancelRural` | FKs a catálogos distintos |
| **Tabla base de datos** | `VALOR_ARANCEL`, `PREDIO_ARANCEL` | `VALOR_ARANCEL_RURAL`, `PREDIO_ARANCEL_RURAL` | Estructura relacional incompatible |

**Justificación técnica:** Los modelos urbanos (`PredioArancel`, `ValorArancel`) están diseñados para valorar predios según características de la **infraestructura vial** (calzada, ancho de vía, servicios). En contraste, los modelos rurales (`PredioArancelRural`, `ValorArancelRural`) valoran según el **potencial productivo del terreno** (región geográfica, grupo de tierra, calidad agronómica). 

Reutilizar los modelos urbanos para rurales requeriría:
- Agregar campos nullable para región, grupo tierra, calidad
- Agregar lógica condicional en serializers y validaciones
- Mantener tablas maestras urbanas que no aplican en contexto rural
- Complejizar las queries con filtros por tipo de predio

La separación mantiene la coherencia del modelo de datos, facilita la mantenibilidad y evita sobrecarga de campos innecesarios.

**D) Campos del Modelo LandBase (Comunes a Urbano y Rural)**

| Campo | Tipo | Descripción | Urbano | Rural |
|-------|------|-------------|--------|-------|
| `id` | AutoField | PK | ✅ | ✅ |
| `ubigeo` | FK→District | Código ubigeo | ✅ | ✅ |
| `cpm` | CharField(50) | Código predio municipal | ✅ | ✅ |
| `cup` | CharField(20) | Código único predial | ✅ | ✅ |
| `status` | SmallInteger | Estado (0=INACTIVO, 1=ACTIVO) | ✅ | ✅ |
| `tipo_predio` | FK→MasterTipoPredio | 1=Urbano, 2=Rural | ✅ | ✅ |
| `resolution_type` | FK→MasterResolutionType | Tipo documento resolución | ✅ | Opcional |
| `resolution_document` | CharField(255) | Número documento (partida) | ✅ | Opcional |
| `en_cartografia` | SmallInteger | 0=Fuera, 1=Dentro | ✅ | ✅ |
| `longitude` | Float | Coordena X | ✅ | ✅ |
| `latitude` | Float | Coordena Y | ✅ | ✅ |
| `id_land_cartographic` | CharField(18) | ID predio cartográfico ArcGIS | ✅ | ❌ |
| `id_plot` | CharField(25) | ID lote cartográfico | ✅ | ❌ |
| `rang_cpu` | Integer | Rango CPU | ✅ | ✅ |
| `cod_ui` | Integer | Código unidad inmobiliaria | ✅ | ✅ |
| `source` | CharField(50) | Origen (registro, carga_masiva, etc.) | ✅ | ✅ |
| `source_information` | CharField(255) | Fuente de información | ✅ | ✅ |
| `condominium` | Float | Condominio | ✅ | ❌ |
| `deduction` | Float | Deducción | ✅ | ❌ |
| `self_assessment_affection` | Float | Autoavaluo afecto | ✅ | ❌ |
| `built_area` | Float | Área construida | ✅ | ❌ |
| `val_act` | Float | Valor actual | ✅ | ✅ |
| `categoria` | Integer | Categoría del predio | ✅ | ✅ |

**E) Campos Específicos del Modelo PredioUrbano**

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `cod_uu` | CharField(4) | Código unidad urbana |
| `habilitacion_name` | CharField(255) | Nombre habilitación |
| `street_type` | FK→MasterTipoVia | Tipo de vía |
| `street_name` | CharField(255) | Nombre de vía |
| `urban_mza` | CharField(10) | Manzana urbana |
| `urban_lot_number` | CharField(20) | Lote urbano |
| `municipal_number` | CharField(30) | Número municipal (puerta) |
| `land_area` | Float | Área de terreno (m²) |
| `front_length` | Float | Longitud de frente |
| `tipo_direccion` | Integer | 1=Urbana, 2=Municipal |
| `urban_address` | CharField(255) | Dirección urbana (autogenerada) |
| `municipal_address` | CharField(255) | Dirección municipal (autogenerada) |

**F) Generación Automática de Direcciones**

El modelo `PredioUrbano` implementa generación automática de direcciones en el método `save()`:

```python
def save(self, *args, **kwargs):
    self.urban_address = self.generar_direccion_urbana()
    self.municipal_address = self.generar_direccion_municipal()
    super().save(*args, **kwargs)
```

- **Dirección urbana**: `TIPO_HABILITACION Mz. XXX Lote XXX TIPO_VIA NOMBRE_VIA TIPO_EDIFICACION NUM_EDIFICACION Piso XXX`
- **Dirección municipal**: `TIPO_HABILITACION TIPO_VIA NOMBRE_VIA NUM_PUERTA TIPO_EDIFICACION NUM_EDIFICACION Piso XXX`

---

### 5.2. Actividad b): Análisis y Ajuste de Flujos Operativos, Validaciones y Reglas de Negocio en Gestor de Predios y Gestor Cartográfico

#### 5.2.1. Gestor de Predios - Flujo Operativo Completo

**A) Diagrama de Integración: Frontend → Backend**

```
┌─────────────────────────────────────────────────────────────────────┐
│         FLUJO OPERATIVO: GESTOR DE PREDIOS (INTEGRADO)             │
└─────────────────────────────────────────────────────────────────────┘

FRONTEND                          BACKEND
│                                 │
├─ Búsqueda Propietario ────────►│ GET /registro/propietarios/buscar/
│                                │◄── OwnerRetriveSerializer
│                                │
├─ Crear Propietario ───────────►│ POST /registro/propietarios/
│                                │◄── OwnerSaveSerializer
│                                │    (unicidad por ubigeo+code)
│                                │
├─ Listar Predios del Owner ────►│ GET /registro/predios/por-propietario/{id}/
│                                │◄── LandBasicListSerializer
│                                │    (15 campos: id, cpm, cup, ubigeo,
│                                │     en_cartografia, tipo_predio,
│                                │     street_name, urban_mza,
│                                │     urban_lot_number, municipal_number,
│                                │     habilitacion_name, type_street_name,
│                                │     direccion_referencial, latitude,
│                                │     longitude)
│                                │
├─ [URBANO] Guardar Predio ─────►│ POST /registro/predios/
│                                │◄── LandSaveSerializer.create()
│                                │    ├── existe_partida (solo tipo=1)
│                                │    ├── crear_cpu()
│                                │    ├── generar_codigo_verificador()
│                                │    ├── crear Land
│                                │    ├── crear LandOwnerDetail
│                                │    ├── crear PredioArancel
│                                │    └── ArcGISService.send()
│                                │
├─ [RURAL] Guardar Predio ──────►│ POST /registro/predios/
│                                │◄── LandSaveSerializer.create()
│                                │    ├── NO valida partida
│                                │    ├── crear_cpu() (sin rang_cpu)
│                                │    ├── crear Land
│                                │    ├── crear LandOwnerDetail
│                                │    ├── crear PredioArancelRural
│                                │    └── NO envía a ArcGIS
│                                │
└─ Consultar Predios ───────────►│ GET /consulta/predios/
                                 │◄── LandSerializer
                                     (lectura completa con aranceles)
```

**B) Validaciones del Módulo de Registro**

| Validación | Ubicación | Regla | Urbano | Rural |
|------------|-----------|-------|--------|-------|
| Partida registral duplicada | `create_land.py:existe_partida()` | Solo `resolution_type_id=1` | ✅ Valida | ❌ No valida |
| Dentro cartografía requiere `rang_cpu` | `serializers.py:LandSaveSerializer` | `en_cartografia=1` → required | ✅ | N/A |
| Dentro cartografía requiere `id_ubicacion` | `serializers.py:LandSaveSerializer` | `en_cartografia=1` → required | ✅ | N/A |
| CPU formato válido | `create_land.py:crear_cpu()` | `RRRRRRRR-UUUU-V` (mod-11) | ✅ | ✅ |
| Código verificador | `create_land.py:generar_codigo_verificador()` | Mod-11 con factores [2-7] | ✅ | ✅ |
| Envío a ArcGIS | `serializers.py:create()` | `if not is_rural` | ✅ | ❌ Excluido |
| Aranceles | `serializers.py:create()` | `tipo_predio.id==2` → rural | ✅ Urbanos | ✅ Rurales |
| Campos inmutables | `serializers.py:update()` | `resolution_document`, `ubigeo`, etc. | ✅ | ✅ |

#### 5.2.2. Gestor Cartográfico (Mantenimiento de Predios)

**A) Adecuaciones Implementadas**

| Componente | Adecuación | Descripción |
|------------|------------|-------------|
| Backend - Serializers | Corrección de `rang_cpu` | Se ajustó el `LandSaveSerializer` del mantenimiento para permitir `rang_cpu` vacío o nulo, alineándolo con el módulo de registro |
| Backend - Views | Corrección de mapeo | Se corrigió la función `map_result_to_land` para asegurar el mapeo correcto de campos entre resultados y modelo Land |
| Frontend - Componente formulario | Validación de partida | Se implementó la validación de partida registral en el formulario de subdivisión, permitiendo verificar unicidad entre sub-predios |
| Frontend - Interfaces | Corrección de imports y tipado | Se corrigieron imports rotos y el typo `rangCup` a `rangCpu` en interfaces y modelos del mantenimiento |

**B) Flujo Operativo del Gestor Cartográfico**

```
┌─────────────────────────────────────────────────────────────────────┐
│              FLUJO OPERATIVO: GESTOR CARTOGRÁFICO                   │
└─────────────────────────────────────────────────────────────────────┘

1. LISTAR PREDIOS DISPONIBLES
   ├── GET /maintenance/land/has-not-applications/
   │   ├── Filtra predios sin solicitudes POR_ATENDER (id_status=1)
   │   ├── Filtra predios con status IN (1, 4)
   │   └── Si busca CUP con solicitud pendiente → 409 CONFLICT
   └── Paginación server-side

2. SELECCIONAR OPERACIÓN DE MANTENIMIENTO
   │
   ├── ACUMULAR (Fusión) ─────────────────────────────────────────┐
   │   ├── idType = 2                                             │
   │   ├── Seleccionar predio base                                │
   │   ├── Agregar resultados (nuevas configuraciones de lote)     │
   │   └── POST /maintenance/application/                         │
   │                                                              │
   ├── SUBDIVIDIR ────────────────────────────────────────────────┐
   │   ├── idType = 3                                             │
   │   ├── Seleccionar predio base                                │
   │   ├── Agregar sub-lotes resultantes                          │
   │   ├── Validaciones (NUEVAS):                                  │
   │   │   ├── validarPartidaLocal                                │
   │   │   │   └── POST /maintenance/land/validar-partida/        │
   │   │   │       Valida unicidad de partida entre sub-predios   │
   │   │   ├── mutuallyExclusiveLotsValidator                      │
   │   │   │   └── Lote y sub-lote mutuamente excluyentes         │
   │   │   └── cpmValidator                                        │
   │   │       └── CPM del sub-lote != CPM del padre              │
   │   └── POST /maintenance/application/                         │
   │                                                              │
   ├── INDEPENDIZAR ──────────────────────────────────────────────┐
   │   ├── idType = 5                                             │
   │   ├── Campos adicionales: indoor, edification, resolution    │
   │   └── POST /maintenance/application/                         │
   │                                                              │
   └── REASIGNAR UBICACIÓN ──────────────────────────────────────┐
       ├── idType = 1                                             │
       ├── Modificar coordenadas (longitude, latitude)            │
       └── POST /maintenance/application/                         │

3. CREAR SOLICITUD (Backend)
   │
   ├── Validaciones previas:
   │   ├── Predios con solicitud POR_ATENDER → 400 error
   │   ├── Predios INACTIVOS → 400 error
   │   ├── Predios SIN CARTOGRAFÍA → 400 error
   │   └── Predios con dirección MUNICIPAL → Solo INDEPENDIZAR/INACTIVAR
   │
   ├── Crear Application (SOLICITUD)
   ├── Crear ApplicationLandDetail tipo=ORIGINAL
   ├── Crear Result + ApplicationResultDetail
   │   └── Valida duplicado de código predio en distrito
   └── Almacenar soporte en Laserfiche

4. ATENDER SOLICITUD (Backend)
   │
   ├── REASIGNAR_UBICACION:
   │   └── Land.update(longitude, latitude)
   │
   ├── INACTIVAR:
   │   └── Land.update(status=INACTIVO)
   │
   ├── SUBDIVIDIR/ACUMULAR:
   │   ├── Land originales → status=INACTIVO
   │   ├── Crear nuevos Land via LandSaveSerializer
   │   │   ├── Genera CPU nuevo via CreateLandService
   │   │   └── Valida partida registral (solo tipo=1)
   │   └── Crear ApplicationLandDetail tipo=RESULTADO
   │
   ├── INDEPENDIZAR:
   │   ├── Land originales → categoria=MATRIZ
   │   ├── Crear nuevos Land via LandSaveSerializer
   │   └── Crear ApplicationLandDetail tipo=RESULTADO
   │
   └── Application → status=ATENDIDO
```

**C) Validaciones del Gestor Cartográfico**

| Validación | Ubicación | Regla | Estado |
|------------|-----------|-------|--------|
| Predios con solicitud pendiente | `LandViewSet.get_has_not_applications()` | Bloquea si hay solicitud POR_ATENDER | ✅ |
| Predios inactivos | `ApplicationViewSet.create()` | No permite crear solicitud | ✅ |
| Predios sin cartografía | `ApplicationViewSet.create()` | No permite crear solicitud | ✅ |
| Dirección municipal restringe tipo | `ApplicationViewSet.create()` | Solo INDEPENDIZAR/INACTIVAR | ✅ |
| Partida registral única (sub-predios) | `LandViewSet.validar_partida()` | POST con lista de partidas | ✅ (NUEVO) |
| Lote/sub-lote excluyentes | Frontend `mutuallyExclusiveLotsValidator` | No ambos vacíos ni ambos llenos | ✅ |
| CPM diferente al padre | Frontend `cpmValidator` | Sub-lote CPM != padre CPM | ✅ |
| Duplicado de predio en distrito | Backend `ResultSerializer` | Valida `cod_pre` no duplicado | ✅ |
| `rang_cpu` en mantenimiento | Backend `LandSaveSerializer` | Permitido null/blank | ✅ (CORREGIDO) |

**D) Modelo de Datos del Gestor Cartográfico**

| Modelo | DB Table | Campos Clave |
|--------|----------|--------------|
| `Application` | `SOLICITUD` | `id`, `id_type` (1-5), `id_status` (1-4), `ubigeo`, `support` |
| `Result` | `RESULTADO` | Hereda `LandBase + PredioUrbano` (misma estructura que Land) |
| `ApplicationLandDetail` | `SOLICITUD_PREDIO` | `application(FK)`, `land(FK)`, `tipo` (ORIGINAL/RESULTADO) |
| `ApplicationResultDetail` | `SOLICITUD_RESULTADO` | `application(FK)`, `result(FK)` |
| `ApplicationObservationDetail` | `SOLICITUD_OBSERVACION` | `application(FK)`, `description`, `img` (Laserfiche) |

#### 5.2.3. Integración entre Gestor de Predios y Gestor Cartográfico

**A) Componentes Compartidos**

| Componente | Uso en Registro | Uso en Mantenimiento |
|------------|-----------------|----------------------|
| `LandSaveSerializer` | Crear/actualizar predios | Crear nuevos predios al atender solicitud |
| `CreateLandService.crear_cpu()` | Generar CPU | Generar CPU para sub-predios |
| `CreateLandService.existe_partida()` | Validar partida | Validar partida entre sub-predios |
| `Land` model | Almacenar predios | Leer predios para mantención |
| `LandOwnerDetail` model | Relación predio-propietario | Validar predios con solicitud |

**B) Diagrama de Integración**

```
┌─────────────────────────────────────────────────────────────────────┐
│         INTEGRACIÓN: REGISTRO ↔ MANTENIMIENTO                      │
└─────────────────────────────────────────────────────────────────────┘

REGISTRO DE PREDIOS
│
├─ Al crear predio urbano:
│   ├── Valida partida registral (create_land.py)
│   ├── Genera CPU (create_land.py)
│   ├── Crea Land + LandOwnerDetail
│   └── Envía a ArcGIS (si habilitado)
│
├─ Al crear predio rural:
│   ├── NO valida partida
│   ├── Genera CPU (create_land.py)
│   ├── Crea Land + LandOwnerDetail
│   └── NO envía a ArcGIS
│
└─ Al consultar predios:
    ├── Filtra por status, ubigeo, cpm, cup
    └── Incluye relación con Owner via LandOwnerDetail

MANTENIMIENTO DE PREDIOS
│
├─ Al listar predios:
│   └── Filtra predios sin solicitudes pendientes
│
├─ Al crear solicitud:
│   ├── Valida predios contra Land (modelo de registro)
│   ├── Crea Result que hereda LandBase + PredioUrbano
│   └── Almacena soporte en Laserfiche
│
├─ Al atender solicitud:
│   ├── USA LandSaveSerializer de registro
│   ├── Genera CPU via CreateLandService
│   ├── Valida partida registral (solo tipo=1)
│   ├── Actualiza status de predios originales
│   └── Crea ApplicationLandDetail tipo=RESULTADO
│
└─ LandViewSet (maintenance):
    ├── Usa LandListSerializer (con has_applications, lands_affected)
    └── Usa ValidarPartidaSerializer (validación en lote)
```

**C) Servicios REST de Integración**

Como parte de la revisión se analizó la interacción existente entre el Gestor de Predios, el Gestor Cartográfico y los servicios de integración de la Plataforma. Se verificó que la comunicación entre los diferentes módulos se realiza mediante servicios REST y componentes especializados, permitiendo el intercambio de información durante los procesos de registro, consulta y actualización de predios.

**Módulo de Registro de Predios (Backend):**

| Endpoint | Método | Servicio | Función |
|----------|--------|----------|---------|
| `/api/v1/lands/registro/predios/` | POST | `LandSaveSerializer` | Crear predio urbano/rural |
| `/api/v1/lands/registro/predios/{id}/` | PATCH | `LandSaveSerializer` | Actualizar predio existente |
| `/api/v1/lands/registro/propietarios/` | POST | `OwnerSaveSerializer` | Crear propietario |
| `/api/v1/lands/registro/propietarios/buscar/` | GET | `CreateAndEditOwnerViewset` | Buscar propietario por DNI/código |
| `/api/v1/lands/registro/predios/por-propietario/{id}/` | GET | `LandBasicListSerializer` | Listar predios de un propietario |
| `/api/v1/lands/registro/predios/validar-arancel/` | GET | `ArancelHistoricoViewSet` | Validar arancel histórico |
| `/api/v1/lands/referencia/valor-arancel/` | GET | `ValorArancelViewSet` | Consultar valor arancelario urbano |
| `/api/v1/lands/referencia/valor-arancel-rural/` | GET | `ValorArancelRuralViewSet` | Consultar valor arancelario rural |
| `/api/v1/lands/referencia/unidad-urbana/` | GET | `UnidadUrbanaViewSet` | Consultar unidades urbanas |
| `/api/v1/lands/referencia/eje-vial/` | GET | `EjeVialViewSet` | Consultar ejes viales |

**Módulo de Consulta de Predios (Backend):**

| Endpoint | Método | Servicio | Función |
|----------|--------|----------|---------|
| `/api/v1/lands/consulta/predios/` | GET | `LandViewSet` | Listar predios con filtros |
| `/api/v1/lands/consulta/predios/{id}/` | GET | `LandSerializer` | Detalle de predio |
| `/api/v1/lands/consulta/propietarios/` | GET | `LandOwnerViewSet` | Listar propietarios |
| `/api/v1/lands/consulta/propietarios/por-predio/{id}/` | GET | `OwnerSerializer` | Propietarios de un predio |
| `/api/v1/lands/consulta/declaracion-jurada/` | GET | `LandOwnerDetailSerializer` | Consultar DJ por predio/propietario |
| `/api/v1/lands/consulta/resumen/` | GET | `SummaryRecordSerializer` | Resumen de predios |
| `/api/v1/lands/consulta/fotos/` | GET | `LandPhotoSerializer` | Fotos de predios |

**Módulo de Mantenimiento / Gestor Cartográfico (Backend):**

| Endpoint | Método | Servicio | Función |
|----------|--------|----------|---------|
| `/api/v1/maintenance/application/` | POST | `ApplicationSerializer` | Crear solicitud de mantenimiento |
| `/api/v1/maintenance/application/{id}/` | PATCH | `ApplicationSerializer` | Actualizar solicitud |
| `/api/v1/maintenance/application/upload-support-file/` | POST | `LaserficheStorage` | Subir soporte a Laserfiche |
| `/api/v1/maintenance/application/update-application-attended/` | POST | `ApplicationViewSet` | Atender solicitud (crear/actualizar predios) |
| `/api/v1/maintenance/land/` | GET | `LandListSerializer` | Listar predios disponibles |
| `/api/v1/maintenance/land/has-not-applications/` | GET | `LandViewSet` | Predios sin solicitudes pendientes |
| `/api/v1/maintenance/land/validar-partida/` | POST | `ValidarPartidaSerializer` | Validar partida registral en lote |
| `/api/v1/maintenance/result/results-by-application/{id}/` | GET | `ResultDetailCustomSerializer` | Resultados de una solicitud |
| `/api/v1/maintenance/observation/` | POST | `ApplicationObservationDetailSerializer` | Crear observación |

**Módulo de Sincronización (Backend - Proxy a NSRTM):**

| Endpoint | Método | Servicio | Función |
|----------|--------|----------|---------|
| `/api/v1/syncronization/listado/` | GET | `SyncronizationViewSet` | Listar DJs pendientes (proxy NSRTM) |
| `/api/v1/syncronization/reprocesos-individuales/` | POST | `SyncronizationViewSet` | Reprocesar 1 DJ (proxy NSRTM) |
| `/api/v1/syncronization/reprocesos-masivos/` | POST | `SyncronizationViewSet` | Reprocesar múltiples DJs (proxy NSRTM) |

**Módulo de Sincronización (Backend - Recepción desde NSRTM):**

| Endpoint | Método | Servicio | Función |
|----------|--------|----------|---------|
| `/api/v1/lands/external/crear-contribuyente/` | POST | `OwnerSRTMSerializer` | Crear/actualizar propietario desde DJ |
| `/api/v1/lands/external/guardar-predio-contribuyente/` | POST | `OwnerDetailSRTMSerializer` | Guardar relación predio-DJ |
| `/api/v1/lands/external/guardar-nivel-construccion/` | POST | `LandNivelConstruccionSerializer` | Guardar niveles de construcción |
| `/api/v1/lands/external/guardar-deuda-contribuyente/` | POST | `OwnerDeudaSerializer` | Guardar deuda del contribuyente |
| `/api/v1/lands/external/consultar-contribuyente-srtm/` | GET | `SRTMViewSet` | Consultar contribuyente en NSRTM |
| `/api/v1/lands/external-srtm/predios/` | GET | `LandSRTMSerializer` | Listar predios activos para SRTM |

**Servicios Frontend (Angular):**

| Módulo | Servicio | Métodos | Endpoints Backend |
|--------|----------|---------|-------------------|
| Registro | `LandRegistryService` | `create()`, `update()`, `search()` | `/lands/registro/predios/`, `/lands/registro/propietarios/` |
| Consulta | `LandSearchService` | `list()`, `detail()` | `/lands/consulta/predios/`, `/lands/consulta/declaracion-jurada/` |
| Mantenimiento | `ApplicationMaintenanceService` | `create()`, `getList()`, `uploadFile()` | `/maintenance/application/` |
| Mantenimiento | `LandMaintenanceService` | `getList()`, `getHasNotApplicationsList()` | `/maintenance/land/` |
| Mantenimiento | `DetailObservedService` | `getObservation()` | `/maintenance/observation/` |
| Mantenimiento | `CFLoteService` | `getList()` | ArcGIS MapServer (externo) |
| Sincronización | `SynchronizationDjService` | `synchronizationAll()`, `synchronizationIndividual()`, `synchronizationMassive()` | `/syncronization/listado/`, `/syncronization/reprocesos-individuales/`, `/syncronization/reprocesos-masivos/` |
| Integración | `IntegrationService` | `getLandOwnerNSRTM()` | `/lands/external/consultar-contribuyente-srtm/` |

**Servicios Externos Integrados:**

| Servicio | URL | Uso |
|----------|-----|-----|
| NSRTM DJ Predial | `{URL_API_NSRTM_SERVICES}/djpredial/servicios-externos/` | Sincronización de Declaraciones Juradas |
| NSRTM Contribuyente | `{URL_API_NSRTM_SERVICES}/contribuyente/contribuyentes/consultas-externos/` | Consulta de contribuyentes |
| ArcGIS FeatureServer | `{HOST_ARCGIS}{FEATURE_PATH}/addFeatures` | Envío de predios urbanos a cartografía |
| Laserfiche | `LaserficheStorage` | Almacenamiento de soportes y documentos |
| SRTM Capa | `https://srtmcapa.mineco.gob.pe/v1/nsrtm-services/` | Servicios externos SRTM |

La integración implementada garantiza que las modificaciones realizadas sobre la información predial sean reflejadas de manera consistente tanto en la base de datos como en los servicios cartográficos publicados, contribuyendo a mantener la integridad de la información administrada por la Plataforma.

#### 5.2.4. Endpoints de Sincronización y Visualización de Declaraciones Juradas (DJ)

**A) Arquitectura de Sincronización DJ**

El sistema de sincronización de Declaraciones Juradas (DJ) opera como un puente entre el sistema externo NSRTM (Núcleo de Servicios de Registro de Tributos Municipales) y la Plataforma de Catastro Fiscal:

```
┌─────────────────────────────────────────────────────────────────────┐
│              ARQUITECTURA DE SINCRONIZACIÓN DJ                      │
└─────────────────────────────────────────────────────────────────────┘

SISTEMA EXTERNO (NSRTM)
│
├── API DJ Predial
│   ├── GET /djpredial/servicios-externos/listado
│   │   └── Retorna listado de DJs para sincronización
│   ├── POST /djpredial/servicios-externos/reprocesos-individuales
│   │   └── Reprocesa una DJ específica
│   └── POST /djpredial/servicios-externos/reprocesos-masivos
│       └── Reprocesa múltiples DJs en lote
│
└── Autenticación: JWT Bearer Token (generado via generar_token_srtm())

                    │
                    ▼

PLATAFORMA CATASTRO FISCAL (Backend Django)
│
├── app: syncronization (NO CAMBIAR - URLs ya compartidas con equipo SRTM)
│   ├── SyncronizationViewSet
│   │   ├── GET /syncronization/listado → Proxy a NSRTM
│   │   ├── POST /syncronization/reprocesos-individuales → Proxy a NSRTM
│   │   └── POST /syncronization/reprocesos-masivos → Proxy a NSRTM
│   │
│   └── Serializers:
│       ├── SincronizacionListadoSerializer
│       ├── SincronizacionReprocesarIndividualSerializer
│       └── SincronizacionReprocesarMasivoSerializer
│
├── Módulo Lands (recepción de datos DJ)
│   ├── SRTMViewSet (endpoints de creación)
│   │   ├── POST /lands/external/crear-contribuyente/
│   │   ├── POST /lands/external/guardar-predio-contribuyente/
│   │   ├── POST /lands/external/guardar-nivel-construccion/
│   │   └── POST /lands/external/guardar-deuda-contribuyente/
│   │
│   └── LandOwnerDetailViewSet (consulta DJ)
│       └── GET /lands/consulta/declaracion-jurada/
│
└── Modelo LandOwnerDetail (almacena datos DJ)
    ├── numero_dj: Número de declaración jurada
    ├── fecha_dj: Fecha de la DJ
    ├── estado_dj: Estado de la DJ (0=Pendiente, 1=Procesado)
    └── motivo_dj: Motivo de observación

                    │
                    ▼

FRONTEND (Angular 17)
│
├── Módulo Synchronization
│   ├── SynchronizationDjService
│   │   ├── synchronizationAll() → GET /syncronization/listado
│   │   ├── synchronizationIndividual() → POST /syncronization/reprocesos-individuales
│   │   └── synchronizationMassive() → POST /syncronization/reprocesos-masivos
│   │
│   └── Componentes:
│       ├── SynchronizedRecordsContainerComponent
│       └── TableSynchronizationsProcessedComponent
│
└── Módulo Lands (Gestor de Predios)
    └── LandOwnerDetailViewSet (consulta DJ vinculada a predios)
```

**B) Endpoints de Sincronización DJ**

| Endpoint | Método | Descripción | Parámetros |
|----------|--------|-------------|------------|
| `/syncronization/listado` | GET | Lista DJs pendientes de sincronización | `pageSize`, `pageIndex`, `municipalidadId`, `estadoLogScf` |
| `/syncronization/reprocesos-individuales` | POST | Reprocesa una DJ específica | `logIntegracionId`, `contribuyenteNumero`, `djPredialNumero` |
| `/syncronization/reprocesos-masivos` | POST | Reprocesa múltiples DJs | `municipalidadId`, `estadoLogScf` |

**C) Estructura de Datos DJ (Interface Frontend)**

```typescript
export interface DJ {
    logIntegracionId:    number;    // ID de integración
    municipalidadId:     number;    // Código de municipalidad
    municipalidadAbr:    string;    // Abreviatura
    ubigeoMunicipalidad: string;    // Ubigeo de la municipalidad
    djPredialNumero:     number;    // Número de DJ predial
    contribuyenteNumero: number;    // Número de contribuyente
    fechaProceso:        string;    // Fecha de procesamiento
    estadoLogScfId:      number;    // Estado del log SCF
    estadoLogScfDes:     string;    // Descripción del estado
    observaciones:       string;    // Observaciones
    usuarioAud:          string;    // Usuario de auditoría
    fechaAud:            string;    // Fecha de auditoría
    terminalAud:         string;    // Terminal de auditoría
    listaPredios:        Predio[];  // Lista de predios asociados
}

export interface Predio {
    codCpu:          string;    // Código CPU del predio
    predioCodigo:    number;    // Código del predio
}
```

**D) Flujo de Sincronización DJ**

```
┌─────────────────────────────────────────────────────────────────────┐
│                    FLUJO DE SINCRONIZACIÓN DJ                       │
└─────────────────────────────────────────────────────────────────────┘

1. CONSULTA DE DJs PENDIENTES
   ├── Frontend: SynchronizationDjService.synchronizationAll(params)
   ├── Backend: SyncronizationViewSet.listado()
   ├── Externo: GET /djpredial/servicios-externos/listado
   └── Respuesta: DJResponse { data: DJ[], pageable: Pageable }

2. SINCRONIZACIÓN INDIVIDUAL
   ├── Frontend: sinchronizationsOne(row)
   │   └── Params: { logIntegracionId, contribuyenteNumero, djPredialNumero }
   ├── Backend: SyncronizationViewSet.reprocesos_individuales()
   ├── Externo: POST /djpredial/servicios-externos/reprocesos-individuales
   └── Resultado: Actualiza estado de la DJ

3. SINCRONIZACIÓN MASIVA
   ├── Frontend: sinchronizeMasive()
   │   └── Payload: { municipalidadId, estadoLogScf: 2 }
   ├── Backend: SyncronizationViewSet.reprocesos_masivos()
   ├── Externo: POST /djpredial/servicios-externos/reprocesos-masivos
   └── Resultado: Actualiza múltiples DJs

4. RECEPCIÓN DE DATOS DJ (vía NSRTM → Catastro)
   ├── POST /lands/external/crear-contribuyente/
   │   └── Crea/actualiza propietario con datos de la DJ
   ├── POST /lands/external/guardar-predio-contribuyente/
   │   └── Guarda relación predio-contribuyente con datos DJ:
   │       ├── numero_dj
   │       ├── fecha_dj
   │       ├── estado_dj
   │       └── motivo_dj
   └── POST /lands/external/guardar-nivel-construccion/
       └── Guarda niveles de construcción de la DJ

5. CONSULTA DE DJs EN GESTOR DE PREDIOS
   ├── GET /lands/consulta/declaracion-jurada/
   │   ├── Filtros: land_id, owner_id, cup, ubigeo
   │   └── Retorna: LandOwnerDetailSerializer (con campos DJ)
   └── Visualización en Frontend:
       └── LandOwnerDetail → numero_dj, fecha_dj, estado_dj, motivo_dj
```

**E) Campos DJ en el Modelo LandOwnerDetail**

| Campo | Tipo | Descripción | Origen |
|-------|------|-------------|--------|
| `numero_dj` | CharField(30) | Número de declaración jurada | NSRTM |
| `fecha_dj` | DateField | Fecha de emisión de la DJ | NSRTM |
| `estado_dj` | Integer | Estado de la DJ (0=Pendiente, 1=Procesado) | NSRTM |
| `motivo_dj` | Integer | Motivo de observación de la DJ | NSRTM |
| `usuario_auditoria` | CharField(30) | Usuario que realizó la auditoría | NSRTM |
| `anio_determinacion` | Integer | Año de determinación del impuesto | NSRTM |
| `predial_numero` | Integer | Número predial de la DJ | NSRTM |

**F) Visualización de DJs en el Gestor de Predios**

En el módulo de **Gestor de Predios** (Consulta), las Declaraciones Juradas se visualizan a través del endpoint:

```
GET /api/v1/lands/consulta/declaracion-jurada/
```

**Filtros disponibles:**
- `land_id`: ID del predio
- `owner_id`: ID del propietario
- `cup`: Código Único Predial
- `ubigeo`: Código de ubigeo

**Respuesta (LandOwnerDetailSerializer):**
```json
{
    "id": 123,
    "land": 456,
    "owner": 789,
    "ubigeo": "150101",
    "cup": "15010100001001",
    "numero_dj": "DJ-2024-001234",
    "fecha_dj": "2024-06-15",
    "estado_dj": 1,
    "motivo_dj": null,
    "usuario_auditoria": "admin",
    "anio_determinacion": 2024,
    "predial_numero": 12345,
    "niveles_construccion": [...],
    "obras_complementarias": [...],
    "contribuyente": {
        "id": 789,
        "code": "CONTR-001",
        "dni": "12345678",
        "nombre_completo": "JUAN PEREZ"
    }
}
```

**G) Tabla Resumen: Endpoints de Sincronización DJ**

| Endpoint | Método | Módulo | Función |
|----------|--------|--------|---------|
| `/syncronization/listado` | GET | Synchronization | Lista DJs pendientes |
| `/syncronization/reprocesos-individuales` | POST | Synchronization | Reprocesa 1 DJ |
| `/syncronization/reprocesos-masivos` | POST | Synchronization | Reprocesa múltiples DJs |
| `/lands/external/crear-contribuyente/` | POST | Lands (SRTM) | Crea propietario desde DJ |
| `/lands/external/guardar-predio-contribuyente/` | POST | Lands (SRTM) | Guarda relación predio-DJ |
| `/lands/external/guardar-nivel-construccion/` | POST | Lands (SRTM) | Guarda niveles construcción |
| `/lands/consulta/declaracion-jurada/` | GET | Lands (Consulta) | Consulta DJs por predio/propietario |

**H) Cambios Realizados en el Módulo de Sincronización (Rama mergetestmef vs testmef)**

| Componente | Cambio | Descripción |
|------------|--------|-------------|
| `apps/lands/views/sincronizacion.py` | **NUEVO ARCHIVO** | Se creó el módulo de vistas de sincronización SRTM con endpoints para crear contribuyentes, guardar predios-contribuyente, niveles de construcción y deudas. Incluye `SRTMViewSet` (endpoints de escritura) y `LandSRTMViewSet` (consulta de predios activos). |
| `apps/lands/serializers.py` | Renombramiento `LandOwner` → `Owner` | Todos los serializers que referenciaban `LandOwner` fueron actualizados para usar `Owner`: `OwnerShortSerializer`, `OwnerSerializer`, `OwnerRetriveSerializer`, `OwnerSaveSerializer`, `OwnerSRTMSerializer`, `OwnerDetailSRTMSerializer` |
| `apps/lands/serializers.py` | Nuevos serializers DJ | Se agregaron `LandDetailSRTMSerializer` y `OwnerDetailSRTMSerializer` para manejar datos de Declaraciones Juradas con campos: `numero_dj`, `fecha_dj`, `estado_dj_id`, `motivo_dj_id` |
| `apps/lands/serializers.py` | Campos DJ en `LandOwnerDetail` | Se agregaron campos `numero_dj`, `fecha_dj`, `estado_dj_id`, `motivo_dj_id` al serializer de detalles predio-propietario |
| `apps/lands/serializers.py` | Lógica de sincronización DJ | En `OwnerDetailSRTMSerializer.create_detail()`, se implementó: si el `landOwnerDetail` ya existe, se actualiza `estado_dj=0` (pendiente de procesamiento) antes de crear el nuevo registro |
| `scripts/sync_dj_desarrollo_produccion.py` | **NUEVO SCRIPT** (736 líneas) | Script Python para sincronizar registros con Declaración Jurada desde `GDBPMDF_VALUACION_TAB` (desarrollo) hacia `GDBPMDF_ADM` (producción). Soporta pasos individuales: `--step=propietarios`, `--step=predios`, `--step=predio_propietario`, `--step=niveles`, `--step=obras` |
| `scripts/sql/sync_dj_sp.sql` | **NUEVO SP** (213 líneas) | Stored Procedure de producción para sincronización incremental de DJ con soporte transaccional. Resolución de claves: `cod_cpu+ubigeo` para PREDIO, `cod_contr+ubigeo` para PROPIETARIO. Filtro: `numero_dj IS NULL AND fecha_dj IS NOT NULL` |
| `scripts/sql/sync_dj_sp_test.sql` | **NUEVO SP** (192 líneas) | Versión de prueba del SP con `TOP 1` registros y `COMMIT` (sin `ROLLBACK`) para validación |
| `scripts/sql/sync_dj_agent_job.sql` | **NUEVO SCRIPT** (95 líneas) | Configuración de SQL Agent Job para ejecución programada del SP de sincronización DJ |

**I) Detalle de Cambios en Serializers (Sincronización DJ)**

```python
# ANTES (testmef):
class LandOwnerDetailSRTMSerializer(serializers.Serializer):
    predios = LandDetailSRTMSerializer(many=True)
    # ...
    owners = LandOwner.objects.filter(code=code_owner, ubigeo=ubigeo)

# DESPUÉS (mergetestmef):
class OwnerDetailSRTMSerializer(serializers.Serializer):
    predios = LandDetailSRTMSerializer(many=True)
    # ...
    owners = Owner.objects.filter(code=code_owner, ubigeo=ubigeo)
```

**Campos DJ agregados al LandOwnerDetailSerializer:**
```python
numero_dj = serializers.CharField(allow_null=True)
fecha_dj = serializers.CharField(allow_null=True)
estado_dj_id = serializers.IntegerField(allow_null=True)
motivo_dj_id = serializers.IntegerField(allow_null=True)
```

**Lógica de actualización DJ en `create_detail()`:**
```python
if self.exists_detail(data=data):
    landOwnerDetails = LandOwnerDetail.objects.filter(
        owner=data.get('owner'), 
        land=data.get('land'),
        ubigeo=data.get('ubigeo')
    )
    landOwnerDetails.update(estado_dj=0)  # Marcar como pendiente
detail = LandOwnerDetail.objects.create(**data)
```

**J) Cambios en el Módulo de Sincronización (Rama testmef)**

**1. Nuevo Módulo `apps/syncronization/` (Creado en commit `012b465`)**

Se creó una nueva app Django `syncronization` para manejar la sincronización de Declaraciones Juradas con el sistema externo NSRTM:

| Archivo | Líneas | Función |
|---------|--------|---------|
| `views.py` | 143 | `SyncronizationViewSet` - Proxy a API externa NSRTM |
| `serializers.py` | 59 | Serializers para validación de parámetros |
| `urls.py` | 10 | Registro en `/syncronization/` |
| `apps.py` | 7 | Configuración de la app |

**`SyncronizationViewSet` - 3 Endpoints Proxy:**

| Endpoint | Método | Función | Servicio Externo NSRTM |
|----------|--------|---------|------------------------|
| `/syncronization/listado` | GET | Lista DJs pendientes | `GET /djpredial/servicios-externos/listado` |
| `/syncronization/reprocesos-individuales` | POST | Reprocesa 1 DJ | `POST /djpredial/servicios-externos/reprocesos-individuales` |
| `/syncronization/reprocesos-masivos` | POST | Reprocesa múltiples DJs | `POST /djpredial/servicios-externos/reprocesos-masivos` |

**Serializers de Sincronización:**

```python
class SincronizacionListadoSerializer(serializers.Serializer):
    estado_log_scf_id = serializers.IntegerField(required=False, source='estado-log-scf-id')
    ubigeo = serializers.CharField(required=False, max_length=6)
    page_size = serializers.IntegerField(required=False, default=10, source='page-size')
    page = serializers.IntegerField(required=False, default=1)

class SincronizacionReprocesarIndividualSerializer(serializers.Serializer):
    log_integracion_id = serializers.IntegerField(required=True, source='logIntegracionId')
    contribuyente_numero = serializers.IntegerField(required=True, source='contribuyenteNumero')
    dj_predial_numero = serializers.IntegerField(required=True, source='djPredialNumero')

class SincronizacionReprocesarMasivoSerializer(serializers.Serializer):
    municipalidad_id = serializers.IntegerField(required=True, source='municipalidadId')
    estado_log_scf = serializers.IntegerField(required=True, source='estadoLogScf')
```

**2. Cambios en `apps/lands/views.py` (Vista SRTMViewSet)**

En la rama testmef, la clase `SRTMViewSet` se modificó significativamente:

**Cambios en `consultar_log_scf` (ahora `listado`):**
```python
# ANTES (develop):
external_api_url = f'{settings.URL_API_NSRTM_SERVICES}/djpredial/consultas-externas/consultar-log-scf'

# DESPUÉS (testmef):
external_api_url = f'{settings.URL_API_NSRTM_SERVICES}/djpredial/servicios-externos/listado'
```

**Cambios en `consultar_contribuyente_srtm`:**
```python
# ANTES (develop):
external_api_url = f'{settings.URL_API_NSRTM_SERVICES}/contribuyente/consultas-externas/listar-datos-contribuyente-por-documento'
response = requests.get(external_api_url, params=params)  # Sin autenticación

# DESPUÉS (testmef):
external_api_url = f'{settings.URL_API_NSRTM_SERVICES}/contribuyente/contribuyentes/consultas-externas/busqueda-por-ubigeo-codigo-contribuyente'
headers = {
    'Authorization': f'Bearer {access_token_srtm}',
    'Content-Type': 'application/json',
    'client-nsrtm': '{"terminal":"1.2.0.0"}'
}
response = requests.get(external_api_url, params=params, headers=headers)  # Con autenticación
```

**Mejoras en manejo de errores:**
```python
# ANTES:
return JsonResponse({'status': response.status_code, 'mensaje': response.json()['mensaje']})

# DESPUÉS:
try:
    data = response.json()
except Exception:
    data = {}
return JsonResponse({
    'status': response.status_code,
    'mensaje': data.get('mensaje', f'Error externo: {response.reason}'),
    'text': data.get('texto', f'texto: {response.text}'),
})
```

**3. Nuevas Vistas en `apps/lands/views.py` (testmef)**

| Nueva Vista | Tipo | Función |
|-------------|------|---------|
| `ArancelHistoricoViewSet` | ModelViewSet | CRUD de aranceles históricos + acción `validar` |
| `ValorArancelViewSet` | ModelViewSet | CRUD de valores arancelarios |
| `LaserFicheTestViewSet` | GenericViewSet | Test de conexión Laserfiche |
| `land_photo_by_ubigeo_cpu` | Función API | Consulta fotos de predios |

```python
# ArancelHistoricoViewSet - Nueva acción validar
@action(methods=['POST'], detail=False, url_path='validar')
def validar(self, request):
    aranceles = request.data.get('aranceles', None)
    for arancel in aranceles:
        arancel_historico = ArancelHistorico.objects.filter(
            anio=arancel.get('anioEjec'),
            val_act=arancel.get('valAct'),
            ubigeo=arancel.get('ubigeo')
        ).first()
        if arancel_historico:
            arancel['idAranc'] = arancel_historico.id_aranc
            arancel['estado'] = 'valido'
        else:
            arancel['idAranc'] = None
            arancel['estado'] = 'error'
    return Response(data=aranceles)
```

**4. Cambios en Endpoints Frontend (`lands-endpoints.ts`)**

```typescript
// Nuevos endpoints agregados:
VALIDAR_ARANCEL: '/lands/registro/predios/validar-arancel/',
VALOR_ARANCEL_RURAL: '/lands/referencia/valor-arancel-rural/',
REGIONES_POR_UBIGEO: (ubigeo: string) => `/lands/referencia/valor-arancel-rural/regiones-por-ubigeo/${ubigeo}/`,
GRUPO_TIERRA_POR_UBIGEO_REGION: (ubigeo: string, region: string) =>
  `/lands/referencia/valor-arancel-rural/grupo-tierra-por-ubigeo-region/${ubigeo}/${region}/`,
CONSULTA_DETALLE_LAND_OWNER: (id: number) => `/lands/consulta/declaracion-jurada/${id}/`,
CONSULTA_DECLARACION_JURADA_LIST: '/lands/consulta/declaracion-jurada/',
CONSULTA_FOTOS: '/lands/consulta/fotos/',
```

**5. Frontend - Módulo `synchronization/` (Componentes)**

| Componente | Archivo | Función |
|------------|---------|---------|
| `SynchronizationComponent` | `synchronization.component.ts` | Componente raíz del módulo |
| `SynchronizedRecordsContainerComponent` | `synchronized-records-container.component.ts` | Contenedor principal con búsqueda, filtros y paginación |
| `TableSynchronizationsProcessedComponent` | `table-synchronizations-processed.component.ts` | Tabla de resultados DJ |
| `FiltersComponent` | `filters.component.ts` | Panel de filtros (estado, municipalidad) |
| `SynchronizationDjService` | `synchronization-dj.service.ts` | Servicio HTTP para endpoints |

**Servicio HTTP:**
```typescript
export class SynchronizationDjService {
    synchronizationAll(params): Observable<DJResponse> {
        return this._httpClient.get<DJResponse>(`${this.apiUrl}/syncronization/listado`, {params});
    }
    synchronizationIndividual(payload: any): Observable<any> {
        return this._httpClient.post<any>(`${this.apiUrl}/syncronization/reprocesos-individuales/`, payload);
    }
    synchronizationMassive(payload: any): Observable<any> {
        return this._httpClient.post<any>(`${this.apiUrl}/syncronization/reprocesos-masivos/`, payload);
    }
}
```

**Interface DJ:**
```typescript
export interface DJ {
    logIntegracionId:    number;
    municipalidadId:     number;
    municipalidadAbr:    string;
    ubigeoMunicipalidad: string;
    djPredialNumero:     number;
    contribuyenteNumero: number;
    fechaProceso:        string;
    estadoLogScfId:      number;    // 1=Sincronizado, 2=No sincronizado, 3=Pendiente
    estadoLogScfDes:     string;
    observaciones:       string;
    listaPredios:        Predio[];
}
```

**Columnas de la Tabla:**
```typescript
displayedColumns = [
    'Nro',                        // Correlativo
    'codigoDeclaracionJurada',    // djPredialNumero
    'codigoContribuyente',        // contribuyenteNumero
    'ListPredios',                // Lista CPUs asociados
    'falloDescripcion',           // observaciones (motivo de fallo)
    'ubigeo',                     // ubigeoMunicipalidad
    'fecha',                      // fechaAud
    'estado',                     // estadoLogScfDes (con colores)
    'actions'                     // Botón sincronizar (solo estadoLogScfId=2)
];
```

**Estados de Sincronización (con colores CSS):**
| ID | Estado | Color |
|----|--------|-------|
| 1 | Sincronizado | `synchronized` (verde) |
| 2 | No sincronizado | `not-synchronized` (rojo) |
| 3 | Pendiente | `pending-synchronized` (amarillo) |

**Funcionalidades del Frontend:**
1. **Búsqueda**: Campo "Cod. DJ o Contribuyente" con debounce
2. **Filtros**: Panel overlay con filtros por estado y municipalidad
3. **Paginación**: Server-side con opciones [5, 10, 25, 50, 100, 250, 500]
4. **Sincronización Individual**: Botón por fila (solo para estadoLogScfId=2)
5. **Sincronización Masiva**: Botón "Sincronizar" en el header
6. **Descarga**: Botón "Descargar" (pendiente de implementación)

---

## 6. Conclusiones

1. **Flujo de registro urbano mejorado:** Se implementaron mejoras significativas en la generación de CPU (uso de `ran_ini_fc`), validación de partida registral (solo para `resolution_type_id=1`), y sincronización automática con ArcGIS FeatureServer para predios urbanos.

2. **Flujo de registro rural implementado:** Se creó un flujo diferenciado para predios rurales, exento de validación de partida registral, con campos específicos (región, grupo tierra, calidad agronómica) y aranceles rurales propios.

3. **Gestor Cartográfico corregido:** Se corrigieron aspectos críticos en el módulo de mantenimiento: imports TypeScript, tipado de `rangCpu`, y se añadió validación de partida registral en el formulario de subdivisión.

4. **Integración entre módulos:** El Gestor Cartográfico reutiliza `LandSaveSerializer` y `CreateLandService` del módulo de registro, garantizando consistencia en la generación de CPU y validación de partidas.

5. **Modelo de propietario unificado:** Se renombró `LandOwner` → `Owner` con migración, mejorando la consistencia de nombres en el dominio.

---

## 7. Recomendaciones

### 7.1. Acciones Inmediatas

1. **Consolidar reglas de negocio:** Crear un módulo `business_rules.py` que centralice las validaciones críticas (partida única, CPU, aranceles).

2. **Habilitar sincronización ArcGIS:** Evaluar `HABILITAR_ENVIO_ARCGIS=true` en staging.

3. **Validar `region_id` obligatorio:** Asegurar que predios rurales exijan región antes de guardar.

### 7.2. Mejoras a Mediano Plazo

4. **Testing de integración:** Agregar pruebas end-to-end para flujos de registro → mantenimiento.

5. **Documentación de endpoints:** Mantener actualizado `lands-register-endpoint.json`.

6. **Optimización de queries:** Agregar índices en campos de filtro frecuentes.

---

## 8. Anexos

### 8.1. Estructura de URLs

```
/api/v1/lands/
├── registro/predios/          # LandCreateAndEditViewset
├── registro/propietarios/     # CreateAndEditOwnerViewset
├── registro/carga-masiva/     # UploadHistoryViewset
├── consulta/predios/          # LandViewSet
├── consulta/propietarios/     # LandOwnerViewSet
├── consulta/declaracion-jurada/ # LandOwnerDetailViewSet
├── referencia/valor-arancel-rural/ # ValorArancelRuralViewSet
├── referencia/unidad-urbana/  # UnidadUrbanaViewSet
├── referencia/eje-vial/       # EjeVialViewSet
└── external-srtm/predios/     # LandSRTMViewSet
```

### 8.2. Enumeraciones

| Enum | Valores |
|------|---------|
| `LandStatusEnum` | ACTIVO=1, INACTIVO=0 |
| `LandCartografiaEnum` | FUERA_CARTOGRAFIA=0, DENTRO_DE_CARTOGRAFIA=1 |
| `ApplicationTypeEnum` | REASIGNAR=1, ACUMULAR=2, SUBDIVIDIR=3, INACTIVAR=4, INDEPENDIZAR=5 |
| `ApplicationStatusEnum` | POR_ATENDER=1, ATENDIDO=2, OBSERVADO=3, DE_BAJA=4 |

---

**Fecha de elaboración:** 22 de julio de 2026
**Autor:** Consultor Técnico - Plataforma de Catastro Fiscal
