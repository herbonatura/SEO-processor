---
applyTo: "**"
description: "Instrucciones para el proyecto SEO-processor: herramienta modular Python para optimizar contenido SEO de productos OpenCart 1.5.6 en herbonatura.es mediante extracción a Markdown, optimización manual con Copilot, y actualización en BD"
---

# SEO-processor - Instrucciones Completas de GitHub Copilot

**Versión 5.0** | Última actualización: 11 de noviembre de 2025

## 📋 TABLA DE CONTENIDOS
1. **Descripción General** - Qué es SEO-processor
2. **Stack Tecnológico** - Tecnologías y dependencias
3. **Arquitectura** - Estructura de directorios y managers
4. **Flujo de Trabajo (3 Fases)** - Extracción, Optimización, Actualización
5. **Base de Datos OpenCart** - Campos, convenciones y SQL
6. **Patrones y Convenciones** - Código, commits, git
7. **Puntos Clave** - Lo que siempre hacer y nunca hacer

## 1. Descripción General del Proyecto

**SEO-processor** es una herramienta Python modular diseñada para optimizar contenido de productos en OpenCart 1.5.6 (herbonatura.es) mediante un flujo de tres fases:
1. **Extracción**: Obtiene productos de MySQL y los convierte a Markdown
2. **Optimización**: Editor manual asistido por Copilot Chat
3. **Actualización**: Parsea Markdown y actualiza la base de datos

**Filosofía**: 
- ✅ Simple y práctico (sin sobre-ingeniería)
- ✅ Modular con managers separados por responsabilidad
- ✅ Seguro (nunca edita original/, solo processed/)
- ✅ Versionado (dumps timestamped preservan historial)
- ✅ Revisión manual (supervisión humana de cambios)
- No hagas tests, no hagas ficheros de prueba de ningún tipo
- No crees resúmnenes ni documentación adicional, ni informes ni ficheros ni logs ni scrips de prueba.

## 2. Stack Tecnológico

- **Lenguaje**: Python 3.x
- **Base de Datos**: MySQL (OpenCart 1.5.6) en herbonatura.es
- **Integración IA**: GitHub Copilot para optimización de contenido
- **Workflow**: GitFlow (branching strategy)
- **Commits**: Conventional Commits format
- **Dependencias principales**:
  - `python-dotenv==1.0.0` - Variables de entorno
  - `mysql-connector-python==8.0.33` - Conexión MySQL
  - `markdown==3.4.1` - Conversión Markdown → HTML

## 3. Arquitectura y Componentes

### 3.1 Estructura de Directorios

```
SEO-processor/
├── main.py                          # Entry point único (menú interactivo)
├── .env                             # Credenciales MySQL (no en git)
├── .env.example                     # Plantilla de variables
├── .gitignore                       # Ignora dumps y archivos temporales
├── README.md                        # Documentación principal
├── requirements.txt                 # Dependencias Python
├── scripts/
│   ├── __init__.py
│   ├── query_manager.py            # Extrae productos de BD → Markdown
│   ├── update_manager.py           # Parsea Markdown → Actualiza BD
│   ├── file_manager.py             # Gestiona estructura de dumps
│   ├── db_manager.py               # Conexión MySQL centralizada
│   └── utils.py                    # Funciones compartidas
├── data/
│   ├── products/
│   │   ├── dump-2025-11-10-1830/  # Dump versionado por timestamp
│   │   │   ├── original/           # ✅ Backup inmutable (snapshot DB)
│   │   │   │   ├── 1-producto.md
│   │   │   │   └── ...
│   │   │   ├── processed/          # ✅ Copia editable (SEO optimizada)
│   │   │   │   ├── 1-producto.md
│   │   │   │   └── ...
│   │   │   └── info.json           # Metadata de operación
│   │   ├── dump-2025-11-11-1540/
│   │   └── .gitkeep
│   ├── categories/                 # Futuro: categorías
│   ├── import/                     # Archivos .txt con IDs para batch
│   └── .gitkeep
└── .github/
    └── instructions/
        └── project.instructions.md # Este archivo
```

### 3.2 Managers (Responsabilidad Única)

#### **QueryManager** (`scripts/query_manager.py`)
**Responsabilidad**: Extrae productos de BD y convierte a Markdown

**Métodos principales**:
- `extract_batch(limit)` - Extrae N primeros productos
- `extract_by_id(product_id)` - Extrae 1 producto por ID
- `extract_by_ids(product_ids)` - Extrae múltiples por array de IDs
- `extract_from_file(file_path)` - Extrae desde fichero .txt en data/import/
- `convert_to_markdown(product)` - Convierte dict producto → Markdown

**Flujo**:
1. Conecta a BD OpenCart (tabla `product_description`)
2. Ejecuta SELECT para obtener productos
3. Convierte cada producto a diccionario Python
4. Genera Markdown formateado
5. Crea dump timestamped: `dump-YYYY-MM-DD-HHMM/`
6. Guarda original en `original/`
7. Copia automáticamente a `processed/`
8. Crea `info.json` con metadata

**Salida Markdown**:
```markdown
# Product ID: 123
# Language ID: 1

## Name
Nombre del Producto

## Summary
Resumen breve

## Description
Descripción en HTML (se convierte a Markdown en edición)

## Meta Title
Título para SEO

## Meta Description
Descripción meta

## Meta Keyword
palabras, clave, seo
```

#### **UpdateManager** (`scripts/update_manager.py`)
**Responsabilidad**: Parsea Markdown editado y actualiza BD

**Métodos principales**:
- `parse_markdown_file(file_path)` - Parsea 1 .md → dict producto
- `parse_all_markdown_files(data_dir)` - Parsea todos los .md de un directorio
- `update_database(products, dry_run)` - Ejecuta UPDATE en BD
- `update_from_dump(dump_dir, dry_run)` - Actualiza desde dump completo
- `update_single_product(file_path, dry_run)` - Actualiza 1 producto
- `get_dump_processed_dirs(products_dir)` - Lista dumps disponibles

**Flujo de actualización**:
1. Lee archivos .md de `processed/`
2. Parsea cada sección (Name, Summary, Description, Meta*)
3. Convierte Markdown → HTML (Description)
4. Prepara UPDATE query parametrizado con language_id = 2 (Español)
5. En dry_run: muestra vista previa
6. En apply: ejecuta UPDATE y COMMIT en BD
7. Reporta productos actualizados

**SQL generado**:
```sql
UPDATE product_description
SET 
    name = %s,
    summary = %s,
    description = %s,
    meta_title = %s,
    meta_description = %s,
    meta_keyword = %s
WHERE product_id = %s AND language_id = %s
```

#### **FileManager** (`scripts/file_manager.py`)
**Responsabilidad**: Organiza estructura de dumps y archivos

**Métodos principales**:
- `create_dump_structure(timestamp)` - Crea original/ + processed/ + info.json
- `save_markdown_file(content, product_id, dump_dir)` - Guarda .md individual
- `copy_original_to_processed(dump_dir)` - Copia de original/ a processed/
- `save_metadata(dump_dir, metadata)` - Guarda info.json

**Flujo**:
1. Recibe lista de productos extraídos
2. Genera timestamp para dump
3. Crea directorio dump-YYYY-MM-DD-HHMM
4. Crea subdirectorios original/ y processed/
5. Guarda cada producto como {id}-{slug}.md
6. Copia todos de original/ a processed/
7. Genera info.json con metadata

#### **DbManager** (`scripts/db_manager.py`)
**Responsabilidad**: Conexión centralizada a MySQL

**Función principal**:
- `get_db_connection()` - Retorna conexión MySQL desde `.env`


### 3.3 Utilidades Compartidas (`scripts/utils.py`)

**Funciones**:
- `extract_field(content, field_name)` - Extrae sección del Markdown
- `convert_markdown_to_html(text)` - Markdown → HTML con markdown library
- `generate_slug(text)` - Genera slug URL-friendly desde texto

## 4. Flujo Operacional Completo (3 Fases)

### Fase 1️⃣: Extracción (QueryManager → Markdown)

**Menú interactivo**:
```
python main.py
→ Selecciona: 1 (Extracción)
```

**Opciones de extracción disponibles**:
1. **Por lotes**: Extrae N primeros productos
2. **Por ID individual**: Extrae 1 producto específico
3. **Por array de IDs** ⭐: Extrae múltiples productos (ej: 1,2,3,5)
4. **Desde fichero**: Lee lista de IDs desde `data/import/*.txt`

**Flujo interno**:
1. Conecta a BD OpenCart (`product_description`)
2. Ejecuta SELECT para obtener datos
3. Convierte contenido HTML → Markdown
4. Crea dump timestamped: `data/products/dump-YYYY-MM-DD-HHMM/`
5. Guarda archivos originales en `original/`
6. Copia automáticamente a `processed/` (para edición)
7. Crea `info.json` con metadata de operación

**Salida de archivos**:
```
data/products/dump-2025-11-11-1545/
├── original/           # Backup inmutable (referencia)
│   ├── 1-product.md
│   └── 2-product.md
├── processed/          # Copia editable
│   ├── 1-product.md   # ← EDITAR AQUÍ
│   └── 2-product.md
└── info.json          # Metadata: timestamp, operación, IDs, estado
```

### Fase 2️⃣: Optimización (Manual + Copilot Chat)

**Workflow manualizado** (sin automatización):

1. Abre archivo Markdown: `data/products/dump-YYYY-MM-DD-HHMM/processed/{id}-producto.md`
2. En VS Code, invoca **Copilot Chat**
3. Pide optimizaciones SEO para cada sección
4. Usuario revisa y aplica cambios
5. Guarda archivo (UTF-8)

**Campos editables en Markdown**:
- ✅ `## Name` - Título del producto (patrón: "Cantidad - Ingrediente - Tipo - MARCA")
- ✅ `## Summary` - Resumen breve (1-2 frases, muy relevante para SEO)
- ✅ `## Description` - Contenido completo (se convierte Markdown → HTML)
- ✅ `## Meta Title` - Título para SERP Google (50-60 caracteres)
- ✅ `## Meta Description` - Meta description (150-160 caracteres)
- ✅ `## Meta Keyword` - Palabras clave (8-12 términos separados por comas)

**⚠️ NO TOCAR**:
- ❌ Primera línea `# Product ID: 123`
- ❌ Archivos en carpeta `original/` (solo para referencia)

### Fase 3️⃣: Actualización (UpdateManager → Base de Datos)

**Menú interactivo**:
```
python main.py
→ Selecciona: 2 (Actualizar)
```

**Opciones de actualización**:
1. **Dry Run (Vista previa)**: Muestra cambios sin aplicarlos
2. **Apply (Aplicar)**: Ejecuta UPDATE en BD (requiere confirmación)

**Flujo interno**:
1. Lee archivos `.md` de `processed/`
2. Parsea cada archivo extrayendo campos
3. Parsea cada sección (Name, Summary, Description, Meta*)
4. Convierte Markdown → HTML (campo Description)
5. Prepara consultas UPDATE parametrizadas
6. En **dry_run**: muestra vista previa de cambios
7. En **apply**: ejecuta UPDATE + COMMIT en BD
8. Reporta productos actualizados exitosamente

**SQL ejecutado** (ejemplo):
```sql
UPDATE product_description
SET 
    name = %s,
    summary = %s,
    description = %s,
    meta_title = %s,
    meta_description = %s,
    meta_keyword = %s
WHERE product_id = %s AND language_id = %s
```

**Confirmación en modo Apply**:
```
⚠️ MODO APLICAR CAMBIOS - Se modificará la base de datos
¿Estás seguro? (escribe 'si' para confirmar): si

✓ Actualizado Producto ID 1 (Idioma 1)
✓ Actualizado Producto ID 2 (Idioma 1)
✅ 2 producto(s) actualizado(s) correctamente
```

## 5. Base de Datos OpenCart 1.5.6

### 5.1 Tabla `product_description` - Campos SEO

| Campo | Tipo | Descripción | Longitud |
|-------|------|-------------|----------|
| `product_id` | INT | ID único producto | - |
| `name` | VARCHAR | Título del producto | 255 |
| `summary` | TEXT | Resumen breve visible | - |
| `description` | LONGTEXT | Descripción completa (HTML) | - |
| `meta_title` | VARCHAR | Título para SERP Google | 255 |
| `meta_description` | VARCHAR | Description meta para SERP | 255 |
| `meta_keyword` | VARCHAR | Palabras clave SEO | 255 |

### 5.2 Campos Detallados

#### 1. **Name** - Título del Producto
- **Patrón obligatorio**: "Cantidad/Formato - Ingrediente - Tipo - MARCA"
- **Ejemplos**:
  - "30ml Mezcla Difusor Eucalipto Purificador - PRANAROM"
  - "500ml Gel Ducha Aloe Vera Orgánico - HERBONATURA"
  - "60 Cápsulas Ashwagandha KSM-66 Estrés - NATUREMOST"
- **Importancia**: Muy visible, primera impresión cliente + SEO

#### 2. **Summary** - Resumen Breve SEO
- **Longitud**: 100-150 caracteres
- **Propósito**: Breve resumen visible arriba del contenido
- **Ejemplo**: "Mezcla sinérgica de aceites esenciales 100% puros que purifica el aire"
- **Importancia**: Alto impacto en CTR y decisión de compra

#### 3. **Description** - Descripción Completa (Campo Clave)
- **Propósito**: Información detallada, beneficios, modo de uso
- **Formato**: Se guarda como HTML en BD, se edita como Markdown

**ESTRUCTURA OBLIGATORIA DE SUBSECCIONES (### H3):**

1. **### Descripción Detallada** - Qué es el producto, cómo se usa y qué lo diferencia. Tono informativo, cercano y natural.

2. **### Propiedades y Beneficios** - Describe los beneficios de forma legible. Puedes usar listas con guiones (-) si es necesario, aunque se prefiere expresarlo en frases completas, separadas por comas o puntos y coma, manteniendo lenguaje natural y fluido.

3. **### Ingredientes y Composición** - Incluye solo ingredientes confirmados e INCI si está disponible en el texto a procesar. No inventar ni abreviar en exceso.

4. **### Cómo Usarlo Correctamente** - Modo de uso, frecuencia y consejos prácticos. Lenguaje directo y fácil de entender.

5. **### Preguntas Frecuentes (FAQ)** - Contiene 3-4 preguntas con sus respuestas (#### H4):
   - **#### ¿Para qué sirve?** - Redacción clara, tono cercano
   - **#### ¿Qué lo diferencia?** - Explicación comprensible sin tecnicismos innecesarios
   - **#### ¿Quién puede usarlo?** - Describe de forma amable los perfiles adecuados
   - *(Opcional: preguntas adicionales si son relevantes para el producto)*

6. **### Datos del Fabricante - [MARCA]** - Breve historia, certificaciones y filosofía, con tono humano y profesional (E-E-A-T).

7. *(Opcional) **### Recomendado Para…** - Perfiles de usuario o situaciones ideales, sin exageraciones.*

8. *(Opcional) **### Ventajas Frente a Otros Productos Similares** - Diferenciadores reales (pureza, origen, formato, sostenibilidad) expresados con frases completas.*

#### 4. **Meta Title** - Título para SERP
- **Longitud**: 50-60 caracteres máximo
- **Estructura**: [Palabra Clave] | [Beneficio] | [Marca]
- **Ejemplo**: "Mezcla Difusor Eucalipto | Purifica el Aire | PRANAROM"
- **Importancia**: VITAL para CTR y ranking Google

#### 5. **Meta Description** - Description Meta para SERP
- **Longitud**: 150-160 caracteres máximo
- **Estructura**: [Beneficio] + [Características] + [CTA]
- **Ejemplo**: "Purifica tu hogar con aceites esenciales 100% BIO. Mezcla Eucalipto, Ravintsara y Laurel. ¡Compra ahora!"
- **Importancia**: VITAL para CTR desde búsqueda

#### 6. **Meta Keyword** - Palabras Clave Meta
- **Cantidad**: 8-12 términos separados por comas
- **Elementos a incluir**: Nombre, ingredientes, beneficios, marca, certificaciones
- **Ejemplo**: "mezcla difusor eucalipto, aceites esenciales bio, purificador aire, aromaterapia, pranarom"
- **Importancia**: Baja para Google (ignoradas) pero útil para búsqueda interna

### 5.3 Configuración de Base de Datos
- **Host**: herbonatura.es
- **Database**: opencart_6
- **User**: herbo2017
- **Tabla principal**: `product_description` (sin prefijo)
- **Otras tablas relevantes**: `product`, `category_description`, `url_alias`, `product_to_category`

### 5.4 Operaciones con Base de Datos
- Usar **consultas parametrizadas** (previene SQL injection)
- Manejar **conexiones apropiadamente** (abrir/cerrar)
- Siempre **usar try/except** para errores MySQL
- Usar variables de entorno para credenciales (`.env`)

### 5.5 Estructura de Dumps (Versionado)

Cada extracción crea dump timestamped en `data/products/dump-YYYY-MM-DD-HHMM/`:
```
dump-2025-11-11-1545/
├── original/              # Backup inmutable (snapshot DB)
├── processed/             # Copia editable (para optimizar)
└── info.json              # Metadata de operación
```

**Estructura info.json**:
```json
{
  "timestamp": "2025-11-11T15:45:30.123456",
  "operation": "extract_by_ids",
  "product_ids": [1, 2, 3, 5],
  "file_count": 4,
  "status": "success",
  "dump_directory": "data/products/dump-2025-11-11-1545"
}
```

**Ventajas del versionado**:
- ✅ Historial preservado de cada extracción
- ✅ Múltiples dumps = múltiples versiones
- ✅ Seguridad: `original/` nunca se modifica
- ✅ Audit trail: comparar `original/` vs `processed/` = cambios exactos

## 6. Dependencias y Configuración

### 6.1 Requirements.txt

```
python-dotenv==1.0.0       # Variables de entorno
mysql-connector-python==8.0.33  # Conexión MySQL
markdown==3.4.1            # Conversión Markdown → HTML
```
## 7. Patrones y Convenciones de Código

### 7.1 Nombres de Variables y Funciones
- Nombres en **inglés** para clases y métodos
- **snake_case** para funciones y variables
- **PascalCase** para clases
- **UPPER_CASE** para constantes

### 7.2 Funciones Compartidas Útiles
- `extract_field(content, field_name)` - Extrae sección del Markdown usando regex
- `convert_markdown_to_html(text)` - Convierte Markdown a HTML con markdown library
- `generate_slug(text)` - Genera slug URL-friendly desde texto

### 7.3 Manejo de Errores
Siempre usar try/except en operaciones de BD:
```python
try:
    cursor = get_db_connection().cursor()
    cursor.execute(query, values)
    results = cursor.fetchall()
except mysql.connector.Error as e:
    print(f"❌ Error BD: {e}")
    return None
finally:
    cursor.close()
    conn.close()
```

### 7.4 Emojis para Mensajes de Usuario
- ✅ Éxito
- ❌ Error
- 📁 Directorios
- 📝 Información
- 🔍 Vista previa
- ⚠️ Advertencia
- 💡 Sugerencia

---

## 8. Git Workflow

### 8.1 Conventional Commits
```
feat: add query manager for product extraction
fix: resolve markdown parsing issue
refactor: simplify database connection logic
docs: update README with dump structure
chore: add python-dotenv dependency
```

**Tipos válidos**: feat, fix, refactor, docs, chore, style, test, perf

### 8.2 GitFlow (Branching Strategy)
- `main`: Código production-ready
- `develop`: Rama de integración
- `feature/*`: Nuevas funcionalidades
- `hotfix/*`: Correcciones urgentes

### 8.3 .gitignore
```gitignore
# Ambiente
.env
__pycache__/
*.py[cod]

# Dumps y datos temporales
data/products/dump-*/
data/categories/dump-*/
data/import/*.txt

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
```

## 9. Resumen de Responsabilidades por Archivo

| Archivo | Responsabilidad |
|---------|-----------------|
| `main.py` | Menú interactivo, dispatcher de operaciones |
| `scripts/query_manager.py` | Extrae BD → Convierte a Markdown |
| `scripts/update_manager.py` | Parsea Markdown → Actualiza BD |
| `scripts/file_manager.py` | Organiza dumps, crea estructura directorio |
| `scripts/db_manager.py` | Conexión MySQL centralizada |
| `scripts/utils.py` | Funciones compartidas (slug, regex, HTML) |
| `.env` | Credenciales MySQL (gitignored) |
| `README.md` | Documentación usuario |
| `requirements.txt` | Dependencias Python |
| `project.instructions.md` | Este archivo (contexto técnico IA) |

## 10. Puntos Clave para Recordar

### ✅ SIEMPRE HACER

1. **Editar solo archivos en `processed/`**, nunca en `original/`
2. **Usar menú interactivo** (`main.py`), no scripts directos
3. **Guardar cambios en Markdown** con codificación UTF-8
4. **Ejecutar dry_run (vista previa)** antes de aplicar cambios
5. **Mantener estructura de dumps** intacta (no renombrar)
6. **Usar consultas parametrizadas** en BD (previene SQL injection)
7. **Confirmar antes de aplicar** cambios en BD (⚠️ IRREVERSIBLES)

### ❌ NUNCA HACER

1. **No modificar** archivos en `original/` (solo referencia)
2. **No renombrar** dumps o subdirectorios
4. **No mezclar** productos de diferentes dumps en actualización
5. **No ejecutar** queries SQL directamente sin respaldo
6. **No ignorar** advertencias del menú interactivo
7. **No guardar** credenciales en código (usar `.env`)

### 🎯 OBJETIVO FINAL

Crear sistema **seguro**, **versionado** y **auditable** para optimizar descripción de productos con **supervisión humana** y **asistencia de IA**.

````
