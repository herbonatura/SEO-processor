# SEO-processor

Sistema de gestión de optimización SEO para productos de herbonatura.es. Permite extraer productos de OpenCart 1.5.6, optimizarlos con estrategia de engagement y actualizar la base de datos con contenido mejorado.

## 🎯 Características

- ✅ **Extracción versioning**: Crea dumps timestamped con estructura `original/` y `processed/`
- ✅ **Flujo separado**: Extrae a `original/` (backup), trabajas en `processed/` (editable)
- ✅ **Conecta con OpenCart 1.5.6**: Lee/escribe en MySQL database
- ✅ **SEO-optimizado**: Estrategia de engagement + conversión
- ✅ **Copilot Chat integration**: Usa `#file:seo.chatmode` para optimizar
- ✅ **Menu interactivo**: Selecciona operaciones desde menú principal
- ✅ **Arquitectura modular**: QueryManager, UpdateManager, FileManager separados

## 📋 Instalación

1. Clonar repositorio:
```bash
git clone https://github.com/herbonatura/SEO-processor.git
cd SEO-processor
```

2. Crear entorno virtual:
```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

4. Configurar variables de entorno:
```bash
cp .env.example .env
# Edita .env con credenciales MySQL y API keys
```

## 🚀 Uso

### Menú Principal
```bash
python main.py
```

Accede a todas las operaciones desde un menú interactivo:
1. **Extraer productos** - Múltiples opciones de extracción
2. **Actualizar productos** - Aplicar cambios desde dumps
3. **Salir** - Cierra la aplicación

### 1. Extraer Productos

Desde el menú (Opción 1):

**Opción 1 - Extraer por lotes:**
- Introduce cantidad de productos
- Se crean en `data/products/dump-YYYY-MM-DD-HHMM/`

**Opción 2 - Extraer producto específico:**
- Ingresa un ID único
- Crea dump con ese producto

**Opción 3 - Extraer múltiples por IDs:**
- IDs separados por comas: `1,2,3,5,10,25,...`
- Máximo ~5000 caracteres en consola

**Opción 4 - Extraer desde fichero:** ⭐ **RECOMENDADO**
1. Crea fichero `.txt` en `data/import/`
2. Añade IDs separados por comas: `1,2,3,5,10,25,...`
3. Sin límite de caracteres
4. Selecciona desde el menú

**Resultado común:**
```
data/products/dump-2025-11-11-1540/
├── original/           ← Backup inmutable (de base de datos)
├── processed/          ← Copia editable (SEO optimizada)
└── info.json           ← Metadata de operación
```

### 2. Optimizar con Copilot Chat

1. Abre archivo desde `processed/`:  
   `data/products/dump-YYYY-MM-DD-HHMM/processed/1-producto.md`
2. En Copilot Chat: Menciona `#file:seo.chatmode`
3. Aplica las optimizaciones sugeridas
4. Guarda cambios

### 3. Actualizar Base de Datos

Desde el menú (Opción 2):

**Modo Vista Previa:**
- Simula actualización sin modificar DB
- Perfecto para revisar cambios

**Modo Aplicar Cambios:**
- Confirma y aplica a la base de datos
- Lee desde `processed/` del dump seleccionado
- Actualiza tabla `product_description` en OpenCart

## 📁 Estructura de Datos

### Estructura General

```
data/
├── products/          ← Dumps de extracción (versionados por timestamp)
├── categories/        ← Preparado para futuras optimizaciones de categorías
├── import/            ← Ficheros de importación (listas de IDs)
└── .gitkeep
```

### 📦 `data/products/` - Dumps de Productos

Cada extracción crea un dump timestamped con estructura:
```
dump-YYYY-MM-DD-HHMM/
├── original/          ← Backup inmutable (snapshot DB)
├── processed/         ← Copia editable (SEO optimizada)
└── info.json          ← Metadata: timestamp, IDs, estado operación
```

**Ejemplos actuales**:
- `dump-2025-11-11-1620/` - Producto 58 (test individual)
- `dump-2025-11-11-1622/` - 21 productos por ID
- `dump-2025-11-12-1131/`, `dump-2025-11-12-1237/`, `dump-2025-11-12-1240/` - Varios batches
- `pruebas-primeras/` - Primeros tests del sistema

### 📂 `data/categories/` 

Estructura preparada para futuras optimizaciones de categorías de OpenCart. Actualmente sin uso.

### 📄 `data/import/` - Ficheros de Importación

Ficheros `.txt` con listas de IDs para extracción batch (sin límite de caracteres):
```
data/import/
├── all-without-meta-title.txt   ← Ejemplo: IDs separados por comas
└── .gitkeep
```

Uso: Selecciona opción "4 - Extraer desde fichero" en el menú

### 📝 Formato de Archivos Markdown

Estructura estándar en directorios `original/` y `processed/`:

```markdown
# Product ID: 123
# Language ID: 1

## Name
Nombre del Producto

## Summary
Resumen breve para SEO

## Description
Descripción completa del producto (se convierte Markdown → HTML)

## Meta Title
Título para SERP Google (50-60 caracteres)

## Meta Description
Descripción meta para búsqueda (150-160 caracteres)

## Meta Keywords
palabras, clave, seo, producto

<!-- language_id: 1 -->
```

**Campos editables en `processed/`**:
- ✅ Name, Summary, Description, Meta Title, Meta Description, Meta Keywords
- ❌ NO editar: comentario `<!-- language_id: X -->` (necesario para actualización)

## 🔄 Flujo Completo

```
1. EXTRAER              2. OPTIMIZAR            3. ACTUALIZAR
   (database)           (Copilot Chat)         (database)
   
original/ ←────────── processed/ ────────→ database
  ↓                        ↓
Backup               [#seo.chatmode]
(inmutable)          (editable)
```

**Flujo de Manager:**
```
QueryManager          UpdateManager          FileManager
  • extract_batch()   • parse_markdown()     • dump_operations()
  • extract_by_id()   • update_database()    • metadata tracking
  • extract_by_ids()  • update_from_dump()   • file organization
  • extract_from_file() • get_dump_dirs()
```

## 🏗️ Arquitectura

### Managers

**QueryManager** (`scripts/query_manager.py`)
- Extrae productos de OpenCart
- Genera dumps timestamped
- Crea markdown desde datos DB

**UpdateManager** (`scripts/update_manager.py`)
- Parsea markdown a diccionarios
- Convierte HTML a markdown (y viceversa)
- Ejecuta UPDATE en OpenCart
- Soporta dry-run para vista previa

**FileManager** (`scripts/file_manager.py`)
- Gestiona estructura de dumps
- Crea directorios `original/` y `processed/`
- Mantiene metadata en `info.json`
- Localiza archivos de importación

**DbManager** (`scripts/db_manager.py`)
- Proporciona conexión a MySQL
- Gestiona credenciales desde `.env`

### Utilidades

- `utils.py`: Funciones compartidas (extract_field, convert HTML/Markdown)

## 🛠 Tech Stack

- **Python 3.8+**
- **MySQL 5.7+** (OpenCart 1.5.6)
- **Markdown** (formato de productos)
- **pathlib** (gestión de archivos)
- **python-dotenv** (configuración)
- **BeautifulSoup4** (conversión HTML/Markdown)

## 📚 Documentación Adicional

- **Gestión de dumps**: Ver `scripts/file_manager.py`
- **Estrategia SEO**: Ver `#file:seo.chatmode` en Copilot Chat
- **Variables de entorno**: Ver `.env.example`

## 📝 Desarrollo

- **Rama principal**: `develop` (herbonatura)
- **Estrategia**: GitFlow
- **Commits**: Conventional Commits
- **Versioning**: Timestamp-based dumps

## ✅ Checklist de Buenas Prácticas

Antes de hacer cambios en producción:
- [ ] Ejecuta extracción (crea dump)
- [ ] Usa Copilot Chat para optimizar (directorio `processed/`)
- [ ] Revisa cambios en modo vista previa (Update → Opción 1)
- [ ] Verifica `info.json` tiene metadata correcta
- [ ] Aplica cambios en modo aplicar (Update → Opción 2)
- [ ] Confirma actualización en base de datos

## 📄 Licencia

MIT
