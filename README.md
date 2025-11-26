# SEO-processor

**Herramienta modular Python para optimización SEO de productos OpenCart 1.5.6**

Sistema de gestión de optimización SEO para [herbonatura.es](https://herbonatura.es). Flujo de tres fases: extracción a Markdown, optimización con GitHub Copilot, y actualización automática en base de datos.

**Versión**: 5.0 | **Estado**: Producción | **Rama**: develop

## 🎯 Características Clave

- ✅ Flujo de 3 fases: Extracción → Optimización → Actualización
- ✅ Versionado de dumps timestamped con backup inmutable (`original/`) + editable (`processed/`)
- ✅ Arquitectura modular: QueryManager, UpdateManager, FileManager, DbManager
- ✅ Seguridad: nunca modifica `original/`, solo `processed/`
- ✅ Validación Markdown: campos requeridos, sin HTML, estructura bien-formada
- ✅ Conversión Markdown ↔ HTML: limpia y semántica
- ✅ Menú interactivo CLI + Copilot Chat integration
- ✅ Batch processing: extrae múltiples productos desde fichero sin límite
- ✅ Dry-run mode: vista previa de cambios antes de aplicar

## 📋 Instalación Rápida

### Requisitos
- Python 3.8+, MySQL 5.7+ (OpenCart 1.5.6), Git

### Pasos

1. **Clonar repositorio:**
   ```bash
   git clone https://github.com/herbonatura/SEO-processor.git
   cd SEO-processor
   ```

2. **Crear entorno virtual e instalar:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configurar credenciales:**
   ```bash
   cp .env.example .env
   # Edita .env con tus credenciales MySQL
   ```

4. **Verificar instalación:**
   ```bash
   python main.py
   ```

## 🚀 Uso Rápido

```bash
python main.py
```

Menú interactivo con 4 opciones:
1. **Extraer productos** (4 formas: lotes, ID, múltiples, fichero)
2. **Actualizar productos** (vista previa o aplicar)
3. **Comprobar productos** (validación de integridad)
4. **Salir**

---

## 📦 Flujo de Tres Fases

### 1️⃣ Extracción: Base de Datos → Markdown

**Opción 1 del menú** ofrece 4 formas:

| Opción | Uso | Límite |
|--------|-----|--------|
| **Lotes** | Extrae N primeros productos | ~50 recomendado |
| **ID único** | Extrae 1 producto por ID | 1 producto |
| **Múltiples IDs** | `1890,1891,1892,...` | ~5000 caracteres |
| **Desde fichero** ⭐ | Lee de `data/import/*.txt` | **Sin límite** |

**Fichero de importación** (`data/import/mi-lista.txt`):
```
1, 2, 3, 5, 10, 25, 1890, 1891, ...
```

**Resultado:**
```
data/products/dump-2025-11-21-1320/
├── original/           ← Backup inmutable (HTML crudo)
├── processed/          ← Copia editable (Markdown)
└── info.json           ← Metadata
```

### 2️⃣ Optimización: Markdown + GitHub Copilot

1. **Abre** archivo de `processed/`: `1890-producto.md`
2. **Copilot Chat** (Cmd+Shift+I): solicita optimización SEO
3. **Edita manualmente** (supervisión crítica):
   - ✅ Edita: Name, Summary, Description, Meta Title, Meta Description, Meta Keywords
   - ❌ Sin HTML: solo Markdown puro (`**negrita**`, `*énfasis*`, párrafos)
4. **Guarda** (Cmd+S)

**Estructura del archivo Markdown:**
```markdown
# Producto - MARCA

**Product ID:** 1890

## Name
Título del producto

## Summary
Resumen breve

## Description
Descripción completa

## Meta Title
Título para SERP

## Meta Description
Description meta

## Meta Keywords
palabras, clave, seo
```

### 3️⃣ Actualización: Markdown → Base de Datos

**Opción 2 del menú:**

1. **Selecciona dump** a actualizar
2. **Vista previa (dry-run)**: revisa cambios sin modificar BD
3. **Aplicar cambios**: ejecuta UPDATE + COMMIT (requiere confirmación)

```bash
Productos a actualizar (5 total): 1890, 1891, 1892, 1903, 1904
✅ 5 producto(s) actualizado(s) correctamente
```

**Internamente:**
- Parsea `.md` de `processed/`
- Valida campos requeridos
- Convierte Markdown → HTML (Description)
- Prepara UPDATE parametrizado
- Ejecuta o muestra vista previa

### 3️⃣ (Alt) Comprobación: Validación de Integridad

**Opción 3 del menú:**

Verifica que los productos contengan los campos requeridos correctamente formateados:

1. **Desde dump**: Selecciona un dump completo y valida todos sus productos
2. **Por ID único**: Valida un producto específico en BD

**Validaciones realizadas:**
- ✅ Campos requeridos presentes (Name, Summary, Description, Meta Title, Meta Description, Meta Keywords)
- ✅ Longitud de campos (Meta Title < 255, Meta Description < 255, etc.)
- ✅ Sin etiquetas HTML en Description (solo Markdown puro)
- ✅ Formato Markdown válido

**Resultado:**
```
✓ Producto 1890: OK
✓ Producto 1891: OK
✗ Producto 1892: FALLO - Meta Keywords faltando
  → Fichero de corrección: data/products/dump-*/correction/1892-producto.md
```

Si hay productos inválidos, el sistema ofrece cargar ficheros de corrección automáticamente.

---

## 📁 Estructura de Directorios

```
SEO-processor/
├── main.py                          # Entry point (menú CLI)
├── requirements.txt
├── README.md
├── .env, .env.example
├── .gitignore
│
├── scripts/
│   ├── core/                        # Funcionalidades compartidas
│   │   ├── exceptions.py, log_manager.py, ui_helpers.py, utils.py
│   │
│   ├── database/                    # Operaciones con BD
│   │   ├── db_manager.py            # Conexión MySQL
│   │   ├── query_manager.py         # BD → Markdown
│   │   ├── update_manager.py        # Markdown → BD
│   │   └── file_manager.py          # Gestión de dumps
│   │
│   ├── markdown/
│   │   └── markdown_manager.py      # Validación y conversión
│   │
│   └── validation/
│       └── check_manager.py         # Comprobación de integridad
│
├── data/
│   ├── products/
│   │   ├── dump-YYYY-MM-DD-HHMM/    # Timestamp-based dumps
│   │   │   ├── original/            # Backup BD (HTML crudo)
│   │   │   ├── processed/           # Copia editable (Markdown)
│   │   │   └── info.json            # Metadata
│   │   └── .gitkeep
│   │
│   ├── categories/                  # Futuro
│   ├── import/                      # Ficheros .txt con IDs
│   └── .gitkeep
│
└── .github/
    ├── instructions/
    │   └── project.instructions.md
    └── prompts/
        └── optimize.prompt.md
```

**Dumps versionados** (`dump-YYYY-MM-DD-HHMM/`):
```
├── original/            # Snapshot BD, nunca se modifica
├── processed/           # Copia editable para optimizar
└── info.json            # Metadata: timestamp, operación, IDs
```

**`info.json` ejemplo:**
```json
{
  "timestamp": "2025-11-21T13:20:30.123456",
  "operation": "extract_by_ids",
  "product_ids": [1890, 1891, 1892],
  "file_count": 3,
  "status": "success"
}
```

**`data/import/` ficheros:** Lista de IDs separados por comas, sin límite de caracteres.

---

## 🏗️ Arquitectura de Managers

| Manager | Responsabilidad | Métodos principales |
|---------|-----------------|-------------------|
| **QueryManager** | Extrae BD → Markdown | `extract_batch()`, `extract_by_id()`, `extract_by_ids()`, `extract_from_file()` |
| **UpdateManager** | Parsea Markdown → Actualiza BD | `parse_markdown_file()`, `parse_all_markdown_files()`, `update_database()` |
| **FileManager** | Organiza dumps y ficheros | `create_dump()`, `save_file()`, `save_metadata()`, `copy_original_to_processed()` |
| **DbManager** | Conexión MySQL centralizada | `get_db_connection()` |
| **MarkdownManager** | Validación y conversión | `extract_field()`, `convert_markdown_to_html()`, `convert_html_to_markdown()`, `validate_file()` |

---

## 📖 Base de Datos OpenCart

### Tabla `product_description`

| Campo | Descripción | Longitud |
|-------|-------------|----------|
| `product_id` | ID único producto | - |
| `name` | Título del producto | 255 |
| `summary` | Resumen breve | - |
| `description` | Descripción (HTML) | - |
| `meta_title` | Título para SERP | 255 |
| `meta_description` | Meta description | 255 |
| `meta_keyword` | Palabras clave | 255 |

### Campos SEO

**Name**: Patrón `[Cantidad] - [Ingrediente] - [Tipo] - [MARCA]` (ej: "30ml Mezcla Difusor Eucalipto Purificador - PRANAROM")

**Summary**: 100-150 caracteres con beneficio principal

**Description**: Contenido detallado (se edita Markdown → se convierte HTML):
- Beneficio emocional + características + modo de uso + preguntas frecuentes + certificaciones

**Meta Title**: 50-60 caracteres máx. Patrón: `[Palabra Clave] | [Beneficio] | [Marca]`

**Meta Description**: 150-160 caracteres máx.

**Meta Keywords**: 8-12 términos separados por comas

#### Estructura Interna de Description (Obligatoria)

El campo `Description` debe contener subsecciones H3 (`###`) que cubran estos **6 conceptos obligatorios** en este orden:

1. **Descripción Detallada** — Qué es el producto, cómo se usa, qué lo diferencia
2. **Propiedades y Beneficios** — Beneficios en lenguaje natural (párrafos o listas)
3. **Ingredientes y Composición** — Ingredientes confirmados + INCI si disponible
4. **Cómo Usarlo Correctamente** — Modo de uso, frecuencia, consejos prácticos
5. **Preguntas Frecuentes (FAQ)** — Contiene 3-4 preguntas H4 (`####`):
   - `#### ¿Para qué sirve?` — Función principal
   - `#### ¿Qué lo diferencia?` — Diferenciadores clave
   - `#### ¿Quién puede usarlo?` — Perfiles de usuario
   - *(Opcional: preguntas adicionales relevantes)*
6. **Datos del Fabricante - [MARCA]** — Historia, certificaciones, filosofía

**Opcionales** (2-3 subsecciones):
- **Recomendado Para…** — Perfiles o situaciones ideales
- **Ventajas Frente a Otros Productos Similares** — Diferenciadores

> **⚠️ NOTA DE NOMENCLATURA:** Los nombres de los headers pueden ser **customizados** si es necesario para SEO (ej: "Solución rápida para..." en lugar de "Descripción Detallada"), SIEMPRE QUE el contenido cubra las 6 áreas obligatorias en orden. Sin embargo, se **recomienda** usar los nombres estándares para mantener consistencia y facilitar validación automatizada.

**Ejemplo con nombres estándares (recomendado):**
```markdown
## Description

### Descripción Detallada
Este mezcla sinérgica de aceites esenciales...

### Propiedades y Beneficios
- Favorece la relajación
- Aroma natural y duradero

### Ingredientes y Composición
Eucalipto (Eucalyptus globulus), Ravintsara...

### Cómo Usarlo Correctamente
Difunde 5-10 gotas en difusor ultrasónico...

### Preguntas Frecuentes (FAQ)

#### ¿Para qué sirve?
Purifica el aire mediante aromaterapia...

#### ¿Qué lo diferencia?
Calidad premium de aceites 100% puros...

#### ¿Quién puede usarlo?
Toda la familia, incluyendo...

### Datos del Fabricante - PRANAROM
Empresa belga con 30+ años...
```

**Ejemplo con nombres customizados (aceptado si cubre las 6 áreas):**
```markdown
## Description

### Solución rápida para el bienestar respiratorio
Este mezcla sinérgica de aceites esenciales...

### Plantas beneficiosas y su función
- Favorece la relajación
- Aroma natural y duradero

### Composición y aceites esenciales
Eucalipto (Eucalyptus globulus), Ravintsara...

### Modo de uso correcto
Difunde 5-10 gotas en difusor ultrasónico...

### Preguntas Frecuentes (FAQ)

#### ¿Para qué sirve?
Purifica el aire mediante aromaterapia...

#### ¿Qué lo diferencia?
Calidad premium de aceites 100% puros...

#### ¿Quién puede usarlo?
Toda la familia, incluyendo...

### Fabricante: PRANAROM
Empresa belga con 30+ años...
```

---

## �� Stack Tecnológico

- **Python 3.8+**, **MySQL 5.7+** (OpenCart 1.5.6)
- **mysql-connector-python**, **python-dotenv**, **markdown**, **pathlib**
- **Git**, **GitHub**, **VS Code**, **GitHub Copilot**

---

## ✅ Checklist Pre-Actualización

Antes de aplicar cambios en BD:

- [ ] Ejecuta extracción (`python main.py` → Opción 1)
- [ ] Verifica dump en `data/products/dump-*/` con `original/`, `processed/`, `info.json`
- [ ] Optimiza contenido desde `processed/` con Copilot Chat
- [ ] Ejecuta vista previa (`python main.py` → Opción 2 → dry-run)
- [ ] Verifica cambios son correctos
- [ ] Aplica cambios (`python main.py` → Opción 2 → apply) con confirmación 'si'

---

## 🐛 Troubleshooting

**"No se puede conectar a la BD"**
- Verifica `.env`: host, user, password, database
- Comprueba: `mysql -u herbo2017 -p`

**"Campo requerido no encontrado: 'Meta Keywords'"**
- Verifica archivo Markdown tenga todas las secciones con nombres exactos

**"Se encontró etiqueta HTML"**
- Reemplaza `<b>` con `**` (negrita Markdown)
- Reemplaza `<i>` con `*` (énfasis Markdown)
- Reemplaza `<br>` con párrafos separados

**"Falta el identificador de producto"**
- No elimines línea `**Product ID:** XXXX`

---

## 📚 Documentación Adicional

- **Instrucciones IA**: `.github/instructions/project.instructions.md`
- **Variables de entorno**: `.env.example`
- **Prompts de optimización**: `.github/prompts/optimize.prompt.md`

---

## 👥 Contribuciones

Reporta bugs en GitHub Issues.

## 📄 Licencia

MIT
