````instructions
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
```bash
python scripts/extract_products.py
```
- Conecta a la base de datos OpenCart
- Extrae descripciones de productos de la tabla `product_description`
- Convierte contenido HTML a Markdown para facilitar edición
- Guarda archivos individuales por producto en `scripts/data/products/`
- Los archivos se nombran: `{product_id}-{nombre-slugificado}.md`
- Si un producto se extrae de nuevo, el archivo se **sobrescribe**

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
Nombre del Producto Aquí

## Description
Descripción del producto en Markdown (se convertirá a HTML)

## Meta Title
Título optimizado para SEO (50-60 caracteres)

## Meta Description
Descripción optimizada para SEO (150-160 caracteres)

## Meta Keywords
palabra1, palabra2, palabra3

## Tags
etiqueta1, etiqueta2

<!-- language_id: 2 -->
```

**Importante:** El comentario HTML `<!-- language_id: X -->` es necesario para el script de actualización. ¡No eliminarlo!

## Guías de Desarrollo

### Estilo de Código
- Mantenerlo simple y legible
- Sin abstracciones innecesarias
- Enfocarse en hacer el trabajo eficientemente
- Preferir nombres de variables claros sobre código "inteligente"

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
2. Invoca el modo SEO en Copilot Chat: `#file:.github/chatmodes/seo.md`
3. El modo analizará y optimizará el contenido automáticamente con estrategias de engagement
4. Revisa las sugerencias y aplícalas
5. Ejecuta `update_products.py` para aplicar cambios a la base de datos

````
