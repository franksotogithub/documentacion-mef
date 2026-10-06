# INFORME TÉCNICO – ENTREGABLE 2

## SERVICIO DE APOYO A LA GESTIÓN Y OPERACIÓN DE LA PLATAFORMA DEL CATASTRO FISCAL

---

**Fecha de presentación:** [FECHA]  
**Plazo de presentación:** Sesenta (60) días calendario a partir de la notificación de la orden de servicio

---

## 5. DESARROLLO

### 5.1 ACTIVIDAD C): ACOMPAÑAMIENTO FUNCIONAL A LOS USUARIOS EN EL USO DE LOS MÓDULOS DE GESTOR DE PREDIOS Y GESTOR CARTOGRÁFICO

La actividad consistió en brindar acompañamiento funcional a los usuarios de la Plataforma del Catastro Fiscal, enfocado en los módulos de **Gestor de Predios** y **Gestor Cartográfico**, con la finalidad de asegurar su correcta aplicación en los procesos operativos.

El acompañamiento se realizó considerando los siguientes criterios:

- Correcta comprensión de las funcionalidades disponibles en cada módulo.
- Capacidad del usuario para ejecutar las operaciones de manera autónoma.
- Identificación de incidencias en la navegación, formulación y visualización de datos.
- Verificación de la correspondencia entre los flujos operativos y las funcionalidades implementadas.
- Retroalimentación directa con los usuarios para la priorización de mejoras.

---

#### 5.1.1 Acompañamiento del módulo Gestor de Predios

El módulo **Gestor de Predios** constituye el componente central de la Plataforma, permitiendo la consulta, registro, actualización y gestión de la información predial a nivel provincial.

##### Funcionalidades acompañadas

Se brindó acompañamiento en las siguientes funcionalidades principales:

| N° | Funcionalidad | Descripción |
|----|---------------|-------------|
| 1 | Listado de predios | Consulta paginada de predios con filtros por ubigeo, CUP, CPM, nombre de vía y estado |
| 2 | Búsqueda de predios | Búsqueda general por código de predio, número de documento o nombre de vía |
| 3 | Registro de predios | Creación de nuevos predios con validación de partida registral y datos de ubicación |
| 4 | Actualización de predios | Modificación de información de predios existentes |
| 5 | Detalle de predio | Visualización completa de la información de un predio, incluyendo propietarios y niveles de construcción |
| 6 | Gestión de propietarios | Registro, consulta y actualización de propietarios vinculados a predios |
| 7 | Relación predio-propietario | Asociación de propietarios a predios con detalle de área, porcentaje y tipo de propiedad |
| 8 | Carga masiva de predios | Importación de predios mediante archivos Excel con validación automática |
| 9 | Exportación de predios | Generación de reportes en formato Excel con los filtros aplicados |
| 10 | Sincronización de datos | Proceso automatizado de sincronización desde CF_PREDIO hacia PREDIO |

##### Aspectos evaluados durante el acompañamiento

Durante el acompañamiento funcional se prestaron especial atención a los siguientes aspectos:

- **Organización de la información:** Se verificó que los campos del listado y el detalle del predio presenten la información de manera clara y ordenada, facilitando la identificación de datos relevantes como el CUP, CPM, dirección y estado del predio.

- **Flujos de registro y edición:** Se acompañó a los usuarios en la ejecución de los procesos de creación y modificación de predios, validando que los formularios presentan los campos requeridos en un orden lógico, con las validaciones correspondientes.

- **Gestión de propietarios:** Se revisó el proceso de vinculación de propietarios a predios, verificando que la información del contribuyente se registre correctamente y se mantenga consistente con los datos del predio.

- **Carga masiva:** Se acompañó a los usuarios en el proceso de importación de predios mediante archivos Excel, validando que el sistema identifique correctamente los registros nuevos, los existentes y aquellos con observaciones.

- **Búsqueda y filtrado:** Se verificó la funcionalidad de búsqueda por diferentes criterios, confirmando que los resultados se presentan de manera oportuna y precisa.

- **Generación de direcciones:** Se validó el proceso de generación automática de direcciones urbanas y municipales según el tipo de dirección configurada para cada predio.

- **Sincronización de datos:** Se explicó a los usuarios el proceso de sincronización programada (6:00 AM, 12:00 PM, 8:00 PM) y su impacto en la disponibilidad de la información.

##### Resultados del acompañamiento

Como resultado del acompañamiento funcional en el módulo Gestor de Predios, se obtuvieron las siguientes conclusiones:

| Aspecto | Resultado |
|---------|-----------|
| Comprensión de funcionalidades | Los usuarios identificaron correctamente las principales operaciones disponibles |
| Operaciones de consulta | Los usuarios pudieron realizar búsquedas y consultas de manera autónoma |
| Registro de predios | Se verificó el correcto funcionamiento del formulario de registro con sus validaciones |
| Gestión de propietarios | Los usuarios comprendieron el proceso de vinculación de propietarios a predios |
| Carga masiva | Se identificó la necesidad de reforzar la capacitación sobre el formato requerido del archivo Excel |
| Exportación | Los usuarios pudieron generar reportes aplicando los filtros necesarios |

---

#### 5.1.2 Acompañamiento del módulo Gestor Cartográfico

El módulo **Gestor Cartográfico** permite la gestión del catálogo de capas geográficas utilizadas en la Plataforma, facilitando la organización y disponibilidad de servicios de información espacial.

##### Funcionalidades acompañadas

Se brindó acompañamiento en las siguientes funcionalidades:

| N° | Funcionalidad | Descripción |
|----|---------------|-------------|
| 1 | Categorías GIS | Gestión de categorías jerárquicas de capas geográficas |
| 2 | Catálogos de servicios | Administración de catálogos con título, descripción e imagen de vista previa |
| 3 | Servicios GIS | Gestión de servicios geográficos con sus URLs de conexión |
| 4 | Visualización de capas | Consulta de las capas disponibles para integración en el componente cartográfico |

##### Aspectos evaluados durante el acompañamiento

- **Organización de categorías:** Se verificó la correcta estructura jerárquica de las categorías GIS, permitiendo una clasificación ordenada de las capas geográficas.

- **Gestión de catálogos:** Se acompañó a los usuarios en la creación y edición de catálogos de servicios GIS, validando que la información descriptiva y visual se registre correctamente.

- **Registro de servicios:** Se revisó el proceso de registro de servicios GIS, verificando que las URLs de conexión y los metadatos asociados se almacenen de manera consistente.

- **Integración con el componente cartográfico:** Se explicó a los usuarios la relación entre los catálogos GIS y la visualización de capas en el mapa, así como la forma de verificar la disponibilidad de los servicios registrados.

##### Resultados del acompañamiento

| Aspecto | Resultado |
|---------|-----------|
| Comprensión de categorías | Los usuarios comprendieron la estructura jerárquica de categorías GIS |
| Gestión de catálogos | Se verificó la correcta creación y edición de catálogos de servicios |
| Registro de servicios | Los usuarios pudieron registrar servicios GIS con sus URLs de conexión |
| Disponibilidad de capas | Se confirmó la correcta disponibilidad de las capas geográficas para su visualización |

---

#### 5.1.3 Observaciones y mejoras identificadas

Durante los acompañamientos funcionales se recopilaron observaciones y oportunidades de mejora, las cuales fueron sistematizadas para su consideración en iteraciones futuras:

| Módulo | Aspecto observado | Acción recomendada |
|--------|-------------------|-------------------|
| Gestor de Predios | Formato de archivo Excel para carga masiva | Reforzar documentación sobre columnas requeridas y formatos aceptados |
| Gestor de Predios | Filtros de búsqueda por estado | Evaluar agregar filtros adicionales por tipo de predio o rango de fechas |
| Gestor de Predios | Mensajes de validación | Considerar mensajes más descriptivos en validaciones de campos |
| Gestor Cartográfico | Organización de categorías | Establecer nomenclatura estándar para categorías y subcategorías |
| Gestor Cartográfico | Documentación de servicios GIS | Incluir instrucciones de verificación de disponibilidad de URLs |

Las observaciones recopiladas serán consideradas en las siguientes iteraciones del proyecto, priorizando aquellas que impactan directamente en la experiencia de usuario y en la eficiencia de los procesos operativos.

---

### 5.2 ACTIVIDAD D): PARTICIPACIÓN EN CAPACITACIONES RELACIONADAS CON EL USO DE LA PLATAFORMA

Como parte de las actividades del servicio se participó en capacitaciones relacionadas con el uso de la Plataforma del Catastro Fiscal. La participación en estas actividades permitió complementar el análisis realizado previamente, debido a que las capacitaciones constituyen un escenario en el cual es posible identificar directamente las principales consultas, dificultades de comprensión y necesidades que se presentan durante el uso de las funcionalidades de la Plataforma.

---

#### 5.2.1 Primera capacitación

| Campo | Detalle |
|-------|---------|
| **Denominación:** | Presentación de las funcionalidades de la Plataforma Catastro Fiscal |
| **Fecha:** | 03/08/2026 |
| **Modalidad:** | Presencial |
| **Organizador:** | DPDFFS |

**Participantes:**

| N° | Nombre | Cargo |
|----|--------|-------|
| 1 | Stephany Chiroque Revolledo | [CARGO] |
| 2 | Daniel Aguado Huaccharaqui | [CARGO] |
| 3 | Oscar Medina Torres | [CARGO] |
| 4 | Frank Soto | [CARGO] |
| 5 | Gaby de Rivera Vega | [CARGO] |
| 6 | [COMPLETAR] | [CARGO] |

**Contenido de la capacitación:**

Durante la primera capacitación se efectuó la presentación y acompañamiento de las funcionalidades implementadas en la Plataforma del Catastro Fiscal. Los temas abordados comprendieron:

- Navegación general de la Plataforma y estructura de menú.
- Módulo de Gestión de Usuarios: registro, consulta, edición y asignación de roles.
- Módulo de Gestión de Predios: consulta, registro, edición y carga masiva.
- Módulo de Gestor Cartográfico: gestión de categorías, catálogos y servicios GIS.
- Procesos de sincronización de datos.
- Generación de reportes y exportaciones.

**Conclusiones:**

La capacitación permitió validar la comprensión de las funcionalidades por parte de los usuarios identificados, así como recopilar consultas y observaciones relacionadas con la operatividad diaria de la Plataforma. Las principales inquietudes se centraron en los procesos de carga masiva y la generación de direcciones.

---

#### 5.2.2 Segunda capacitación

| Campo | Detalle |
|-------|---------|
| **Denominación:** | [COMPLETAR NOMBRE DE LA CAPACITACIÓN] |
| **Fecha:** | [COMPLETAR] |
| **Modalidad:** | [Presencial / Virtual] |
| **Organizador:** | [COMPLETAR] |

**Participantes:**

| N° | Nombre | Cargo |
|----|--------|-------|
| 1 | [COMPLETAR] | [CARGO] |
| 2 | [COMPLETAR] | [CARGO] |
| 3 | [COMPLETAR] | [CARGO] |
| 4 | [COMPLETAR] | [CARGO] |

**Contenido de la capacitación:**

En la segunda capacitación se continuó con la recopilación de información asociada al comportamiento e interacción de los usuarios durante el uso de la Plataforma. La observación estuvo orientada a determinar si las funcionalidades y elementos de interfaz permiten al usuario reconocer adecuadamente:

- La ubicación dentro del flujo de trabajo.
- Las acciones disponibles en cada módulo.
- Los pasos requeridos para completar una operación.
- Los resultados obtenidos luego de ejecutar una acción.
- Los mensajes de confirmación, validación u observación proporcionados por la Plataforma.

Asimismo, las consultas efectuadas durante la capacitación fueron consideradas como una fuente complementaria para identificar oportunidades de mejora relacionadas con la claridad de las interfaces y facilidad de aprendizaje de las funcionalidades.

**Conclusiones:**

La segunda capacitación permitió profundizar en la identificación de necesidades de los usuarios, así como validar los flujos de interacción en un escenario real de uso. Las observaciones recopiladas serán incorporadas en las siguientes iteraciones del proyecto.

---

## 6. CONCLUSIONES GENERALES

1. Los acompañamientos funcionales realizados en los módulos de Gestor de Predios y Gestor Cartográfico permitieron verificar que las funcionalidades implementadas responden a las necesidades operativas de los usuarios de la Plataforma.

2. Se identificaron oportunidades de mejora en aspectos de documentación, organización de información y flujos de interacción, las cuales serán consideradas en iteraciones futuras.

3. La participación en las capacitaciones constituyó un escenario valioso para la retroalimentación directa con los usuarios, permitiendo complementar el análisis funcional realizado previamente.

4. Los usuarios manifestaron comprender las funcionalidades principales de la Plataforma, evidenciando una correcta comprensión de los flujos de trabajo disponibles.

5. Las observaciones y consultas recopiladas durante los acompañamientos y capacitaciones serán priorizadas para su incorporación en las siguientes fases del proyecto.

---

## 7. RECOMENDACIONES

1. **Documentación de usuario:** Elaborar guías de usuario específicas para los módulos de Gestor de Predios y Gestor Cartográfico, enfocadas en los flujos operativos más utilizados.

2. **Capacitación continua:** Programar sesiones periódicas de capacitación para reforzar el uso de funcionalidades y presentar las mejoras implementadas.

3. **Carga masiva de predios:** Reforzar la documentación sobre el formato requerido del archivo Excel, incluyendo ejemplos y validaciones comunes.

4. **Gestor Cartográfico:** Establecer lineamientos para la nomenclatura de categorías y subcategorías GIS, facilitando la organización del catálogo de capas.

5. **Retroalimentación de usuarios:** Implementar un mecanismo formal para la captura y seguimiento de observaciones y sugerencias de los usuarios.

---

## 8. ANEXOS

- **Anexo N° 01:** Acta de Acompañamiento Funcional – Módulo Gestor de Predios
- **Anexo N° 02:** Acta de Acompañamiento Funcional – Módulo Gestor Cartográfico
- **Anexo N° 03:** Registro de Asistencia – Primera Capacitación (03/08/2026)
- **Anexo N° 04:** Registro de Asistencia – Segunda Capacitación
- **Anexo N° 05:** Evidencias fotográficas de las sesiones de acompañamiento
