````instructions
---
applyTo: "**"
description: "Instrucciones para el proyecto SEO-processor en GitHub Copilot"
author: Carlos Medina
version: 3.0
tags: [""]
tools: [""]
globs: [""]
---

# SEO-processor - Instrucciones de GitHub Copilot

## Descripción del Proyecto
SEO-processor es una herramienta en Python diseñada para mejorar y optimizar el contenido de la base de datos de OpenCart 1.5.6 de herbonatura.es usando IA.

## Funcionalidad Principal
1. Conectar a base de datos MySQL (esquema OpenCart 1.5.6)
2. Recuperar descripciones de productos y contenido
3. Optimizar contenido para SEO usando IA (GitHub Copilot)
4. Actualizar base de datos con contenido mejorado

## Filosofía del Proyecto
- **Simple y práctico**: Sin sobre-ingeniería ni arquitecturas complejas
- **Enfocado en utilidad**: Operaciones directas con base de datos y mejoras con IA
- **Directo**: Código simple y mantenible
- **Revisión manual**: Supervisión humana de todos los cambios SEO antes de aplicarlos

## Stack Tecnológico
- **Lenguaje**: Python 3.x
- **Base de Datos**: MySQL (OpenCart 1.5.6) en herbonatura.es
- **Integración IA**: GitHub Copilot para optimización de contenido
- **Workflow**: Estrategia de branching GitFlow
- **Commits**: Formato Conventional Commits

## Workflow: Optimización SEO basada en Markdown

### 1. Fase de Extracción

#### Opción A: Extraer por lotes
```bash
python main.py
# Selecciona: 1 (Extracción) → 1 (Por lotes) → Ingresa cantidad
```

#### Opción B: Extraer producto específico por ID
```bash
python main.py
# Selecciona: 1 (Extracción) → 2 (Producto específico) → Ingresa ID
```

#### Opción C: Extraer múltiples productos por array de IDs ⭐ NUEVO
```bash
# Desde menú interactivo
python main.py
# Selecciona: 1 (Extracción) → 3 (Múltiples por array) → Ingresa: 1,2,3,5

# O desde línea de comandos directamente
python scripts/extract_by_ids.py 1,2,3,5
python scripts/extract_by_ids.py --ids 1 2 3 5
python scripts/extract_by_ids.py --json '[1, 2, 3, 5]'
python scripts/extract_by_ids.py 1,2,3 --output /ruta/personalizada
```

**Características de la extracción por IDs:**
- Conecta a la base de datos OpenCart
- Extrae descripciones de productos de la tabla `product_description`
- Convierte contenido HTML a Markdown para facilitar edición
- Guarda archivos individuales por producto en `scripts/data/products/`
- Los archivos se nombran: `{product_id}-{nombre-slugificado}.md`
- Si un producto se extrae de nuevo, el archivo se **sobrescribe**
- Elimina automáticamente IDs duplicados
- Ordena IDs numéricamente
- Reporta cuáles IDs no se encontraron en la BD
- Soporta múltiples formatos de entrada

### 2. Fase de Optimización (Manual con Copilot)
- Abrir archivos individuales de productos en `scripts/data/products/`
- Usar GitHub Copilot Chat con el modo SEO para optimizar contenido
- Editar Name, Description, Meta Title, Meta Description, Keywords, Tags
- **El Language ID está oculto** en comentario HTML al final del archivo (¡no eliminar!)

### 3. Fase de Actualización
```bash
# Dry run (previsualizar cambios)
python scripts/update_products.py

# Aplicar cambios a la base de datos
python scripts/update_products.py --apply
```
- Lee todos los archivos `.md` de `scripts/data/products/`
- Convierte Markdown → HTML para las descripciones
- Actualiza la tabla `product_description` en la base de datos

## Estructura de Archivos

```
scripts/
├── data/
│   ├── products/          # Archivos markdown de productos (extraídos)
│   │   ├── 50-nombre-producto.md
│   │   └── ...
│   └── categories/        # Futuro: archivos de categorías
├── extract_products.py    # Extraer productos de BD → Markdown
└── update_products.py     # Actualizar BD desde archivos Markdown
```

## Plantilla de Producto en Markdown

```markdown
# Nombre del Producto

> Edita el contenido a continuación para optimizarlo para SEO.
> Después de editar, ejecuta update_products.py para aplicar los cambios.

---

**Product ID:** 50

---

## Name
Nombre del Producto Aquí - FORMATO ESTÁNDAR: "Cantidad y tipo de producto - Ingrediente/Aroma - Formato - MARCA EN MAYÚSCULAS"
Ejemplo: "30ml Mezcla Difusor Eucalipto Purificador - PRANAROM"

## Summary
Breve resumen (1-2 frases) visible para el usuario al inicio, muy relevante para SEO.
Ejemplo: "Mezcla sinérgica de aceites esenciales ecológicos que purifica el aire naturalmente."

## Description
Descripción completa del producto en Markdown siguiendo estructura estándar y homogénea.
Este es el campo clave que se desarrolla en la estrategia SEO con plantilla estructurada.

## Meta Title
Título optimizado para SEO y navegador (50-60 caracteres). Vital para SERP de Google.
Ejemplo: "Mezcla Difusor Eucalipto | Purifica Aire Naturalmente | PRANAROM"

## Meta Description
Descripción meta (<meta name="description">, no visible pero óptima para Google.
150-160 caracteres. Incluir beneficio principal y CTA.

## Meta Keywords
Palabras clave meta optimizadas para Google (8-12 términos relevantes).

<!-- language_id: 2 -->
```

**Importante:** El comentario HTML `<!-- language_id: X -->` es necesario para el script de actualización. ¡No eliminarlo!

## Guías de Desarrollo

### Extracción por Array de IDs (Nueva Funcionalidad)

#### Resumen de cambios
- **Nueva función en `scripts/extract_products.py`**: `extract_products_by_ids(product_ids)` - Extrae múltiples productos por ID desde la BD
- **Nueva función en `main.py`**: `extract_products_by_ids_array()` - Interfaz interactiva para menú
- **Nuevo script `scripts/extract_by_ids.py`** - Herramienta CLI independiente para extracción
- **Nuevo archivo `examples_extract_by_ids.py`** - Ejemplos de uso programático

#### Métodos de uso

**1. Desde el menú interactivo:**
```bash
python main.py
# Selecciona: 1 → 3 → Ingresa IDs (ej: 1,2,3,5)
```

**2. Desde línea de comandos (IDs por comas):**
```bash
python scripts/extract_by_ids.py 1,2,3,5
```

**3. Desde línea de comandos (IDs como argumentos):**
```bash
python scripts/extract_by_ids.py --ids 1 2 3 5
```

**4. Desde línea de comandos (IDs como JSON):**
```bash
python scripts/extract_by_ids.py --json '[1, 2, 3, 5]'
```

**5. Con directorio de salida personalizado:**
```bash
python scripts/extract_by_ids.py 1,2,3 --output /ruta/personalizada
python scripts/extract_by_ids.py --ids 1 2 3 -o ./mis_productos
```

**6. Desde código Python:**
```python
from scripts.extract_products import extract_products_by_ids, convert_to_markdown

product_ids = [1, 2, 3, 5]
products = extract_products_by_ids(product_ids)

for product in products:
    markdown = convert_to_markdown(product)
    print(f"ID: {product['product_id']}, Name: {product['name']}")
```

#### Características
✅ Soporta múltiples formatos de entrada (CSV, args, JSON)  
✅ Validación automática de entrada  
✅ Deduplicación de IDs duplicados  
✅ Ordenamiento numérico de IDs  
✅ Reporta IDs no encontrados en la BD  
✅ Genera archivos Markdown individuales  
✅ Interfaz clara con mensajes de progreso  
✅ Manejo robusto de errores  
✅ Compatible con flujo existente  

#### Flujo de trabajo típico
1. Extraer: `python scripts/extract_by_ids.py 1,5,10,15`
2. Editar en VS Code con Copilot
3. Actualizar: `python main.py → 2 → 2`

### Estilo de Código
- Mantenerlo simple y legible
- Sin abstracciones innecesarias
- Enfocarse en hacer el trabajo eficientemente
- Preferir nombres de variables claros sobre código "inteligente"

### Campos de la Base de Datos (product_description)

Cada producto en OpenCart 1.5.6 tiene estos campos SEO clave:

#### 1. **Name** (Título del Producto)
- **Ubicación BD**: Columna `name`
- **Patrón obligatorio**: "Cantidad/Formato - Ingrediente/Aroma Clave - Tipo de Producto - MARCA EN MAYÚSCULAS"
- **Ejemplos**:
  - "30ml Mezcla Difusor Eucalipto Purificador - PRANAROM"
  - "50ml Aceite Esencial Lavanda Pura Eco - PRANA BIO"
  - "500ml Gel Ducha Aloe Vera Orgánico - HERBONATURA"
- **Importancia**: Muy visible, primera impresión del cliente
- **SEO**: Palabra clave principal debe estar presente

#### 2. **Summary** (Resumen Breve SEO)
- **Ubicación BD**: Columna `summary`
- **Descripción**: Breve resumen (1-2 frases) visible al usuario ARRIBA del contenido principal
- **Longitud**: 100-150 caracteres idealmente
- **Función**: Información muy relevante para SEO porque se muestra primero
- **Ejemplo**: "Mezcla sinérgica de aceites esenciales 100% puros que purifica el aire y favorece la respiración profunda."
- **Importancia**: Alto impacto en CTR y decisión de compra

#### 3. **Description** (Descripción Completa - Campo Clave)
- **Ubicación BD**: Columna `description`
- **Descripción**: Campo libre donde va el contenido desarrollado siguiendo plantilla estándar y homogénea
- **Función**: Información detallada, beneficios, modo de uso, ingredientes
- **Estructura recomendada**:
  1. Beneficio principal (gancho emocional)
  2. Características y composición
  3. Beneficios terapéuticos/funcionales
  4. Modo de uso/aplicación
  5. Certificaciones y calidad
  6. Llamada a la acción sutil
- **Conversión**: Es donde se construye la narrativa persuasiva
- **Formato**: Se guarda como HTML en BD, se edita como Markdown

#### 4. **Meta Title** (`<title>` HTML)
- **Ubicación BD**: Columna `meta_title`
- **Ubicación web**: Pestaña del navegador + SERP de Google
- **Longitud**: 50-60 caracteres (Google trunca a ~600px)
- **Vital para**: SEO y CTR en resultados de búsqueda
- **Estructura**: [Palabra Clave] | [Beneficio] | [Marca]
- **Ejemplo**: "Mezcla Difusor Eucalipto | Purifica el Aire | PRANAROM"
- **Importancia**: CRÍTICA para ranking Google

#### 5. **Meta Description** (`<meta name="description">`)
- **Ubicación BD**: Columna `meta_description`
- **Ubicación web**: NO se muestra visualmente, pero Google la usa para snippet en SERP
- **Longitud**: 150-160 caracteres (Google trunca a ~160 caracteres)
- **Función**: Convencer al usuario a hacer clic desde el resultado de búsqueda
- **Elementos**: Beneficio principal + Características clave + CTA
- **Ejemplo**: "Purifica tu hogar con aceites esenciales 100% BIO de PRANAROM. Mezcla de Eucalipto, Ravintsara y Laurel. Fresco y terapéutico. ¡Compra ahora!"
- **Importancia**: CRÍTICA para CTR desde búsqueda

#### 6. **Meta Keywords** (Palabras clave meta)
- **Ubicación BD**: Columna `meta_keyword`
- **Ubicación web**: `<meta name="keywords">` (ya no usado por Google pero importante para búsqueda interna y otros buscadores)
- **Cantidad**: 8-12 palabras clave relevantes
- **Formato**: Separadas por comas
- **Elementos a incluir**:
  - Nombre del producto
  - Ingredientes principales
  - Beneficios clave
  - Categoría del producto
  - Marca
  - Certificaciones (eco, bio, orgánico)
- **Ejemplo**: "mezcla difusor eucalipto, aceites esenciales prana, purificador aire natural, aromaterapia ecológica, eucalipto ravintsara, aceites bio, difusor ambiente"

### Operaciones con Base de Datos
- Conexiones y consultas MySQL directas
- Enfoque en tablas OpenCart (descripciones de productos, meta, categorías)
- Siempre usar consultas parametrizadas para prevenir SQL injection
- Manejar conexiones de base de datos apropiadamente (abrir/cerrar)

### Guías de Optimización SEO
Al optimizar contenido de productos:
1. **Nombre del Producto**: Claro, descriptivo, incluye palabra clave principal
2. **Descripción**: Lenguaje natural, legible, incluye palabras clave orgánicamente
3. **Meta Title**: 50-60 caracteres, atractivo, incluye palabra clave principal
4. **Meta Description**: 150-160 caracteres, llamada a la acción, incluye palabras clave
5. **Meta Keywords**: 5-10 palabras clave relevantes, separadas por comas
6. **Tags**: Categorías de producto, marcas, características clave

### Conventional Commits
Siempre usar formato Conventional Commits:
- `feat`: Nuevas características
- `fix`: Corrección de errores
- `refactor`: Refactorización de código
- `docs`: Cambios en documentación
- `chore`: Dependencias, configuración, etc.

Ejemplos:
- `feat: add database connection module`
- `feat: implement product description optimizer`
- `fix: resolve MySQL connection timeout`
- `refactor: simplify SEO content processor`

### GitFlow
- `main`: Código listo para producción
- `develop`: Rama de integración
- `feature/*`: Nuevas funcionalidades
- `hotfix/*`: Correcciones urgentes

## Tablas Clave de OpenCart 1.5.6
- `product_description`: Nombres y descripciones de productos
- `product`: Datos principales de productos
- `category_description`: Descripciones de categorías (futuro)
- `url_alias`: URLs SEO
- `product_to_category`: Relaciones producto-categoría

## Configuración de Base de Datos
- **Host**: herbonatura.es
- **Database**: opencart_6
- **User**: herbo2017
- **Tablas**: Sin prefijo (nombres de tabla directos)

## Al Sugerir Código
- Mantener funciones pequeñas y enfocadas
- Incluir manejo de errores para operaciones de base de datos
- Añadir comentarios solo cuando sea necesario
- Usar variables de entorno para datos sensibles (credenciales BD en `.env`)
- Preferir biblioteca estándar cuando sea posible
- Mantener dependencias mínimas

## Uso del Modo Chat SEO
Usa el modo chat personalizado "SEO" al optimizar archivos de productos:
1. Abre un archivo markdown de producto de `scripts/data/products/`
2. Invoca el modo SEO en Copilot Chat: `#file:seo.chatmode`
3. El modo analizará y optimizará el contenido automáticamente con estrategias de engagement
4. Revisa las sugerencias y aplícalas
5. Ejecuta `update_products.py` para aplicar cambios a la base de datos

````
