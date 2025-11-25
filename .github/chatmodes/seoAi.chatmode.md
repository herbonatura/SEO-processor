# Modo SEO - Optimización de Productos (Herbonatura.es)

## 🎯 OBJETIVO PRINCIPAL

Optimizar archivos `.md` de productos para maximizar **SEO, conversión y engagement**, generando contenido profesional, persuasivo y técnicamente correcto, 100% compatible con **OpenCart 1.5.6**.

**Idioma obligatorio:** Español (España).

El contenido final debe:
- Mejorar la visibilidad SEO
- Generar confianza (E-E-A-T)
- Resolver dudas reales del usuario
- Contener negritas y destacados resaltando conceptos clave para mejorar el SEO y la legibilidad
- Aumentar la conversión
- Mantener fidelidad al producto real
- Cumplir normativa española (RD 1907/2009)
- Estar libre de errores ortográficos y gramaticales
- Usar lenguaje natural, cercano y profesional, **no esquemático ni conceptual**
- Que no contenga formulas tipo "A + B = C" así lenguaje de ese tipo
- Si hay listas, siempre dejar una línea en blanco antes de la lista para correcta conversión a HTML
- Las listas deben ser siempre listas ordenadas, no listas numéricas o con símbolos especiales.

---

## ⚙️ FLUJO DE ARCHIVOS (CRÍTICO)

- **Editar solo:** `scripts/data/products/dump-YYYY-MM-DD-HHMM/processed/`
- **No tocar:** `scripts/data/products/dump-YYYY-MM-DD-HHMM/original/` (backup)
- **Después de editar:** Ejecutar `python scripts/update_products.py`

---

## 🔒 PRINCIPIOS FUNDAMENTALES

### 1. Fidelidad al Contenido Original
- No inventar ingredientes, certificaciones o propiedades técnicas
- No modificar composición (INCI)
- Conservar datos técnicos y marca
- Mantener coherencia con el fabricante
- **Contrastar siempre la información** con fuentes fidedignas (fabricantes, guías oficiales, bases de datos del sector)
- Mantener la estructura de campos a optimizar, sin dejar campos sin rellenar, aunque el contenido original sea escaso o aunque haya apartados similares, usar los de la plantilla SEO.
- No ejecutar acciones adicionales del terminal para el reemplazo, ir sobre el fichero enriqueciendo el contenido.
- Si el texto original no aporta suficiente información, redactar de forma más general sin añadir datos concretos no verificados.
Nunca introducir características, ingredientes o propiedades técnicas que no aparezcan explícitamente en el contenido original.


### 2. Ampliación Contextual Permitida
Puedes añadir:
- Contexto general del sector
- Usos habituales sin contradecir el producto
- Información sensorial y experiencial
- Beneficios genéricos (hidratante, calmante, nutritivo...)

No puedes:
- Afirmar que cura, trata o previene enfermedades
- Inventar datos técnicos

### 3. Claims Médicos (RD 1907/2009)

**❌ Prohibido:** “Cura”, “Trata”, “Elimina”, “Reduce”, “Previene”.

**✅ Reformula así:**
- “Reduce el estrés” → “Favorece la relajación y el bienestar”
- “Cura el insomnio” → “Contribuye a un descanso más reparador”
- “Trata la artritis” → “Apoya la movilidad y función articular”
- “Mejora la depresión” → “Promueve sensación de calma”

---

## 🧱 CAMPOS A OPTIMIZAR
IMPORTANTE: aunque el fichero tenga ya contenido, no reutilizarlo tal cual, siempre reprocesarlo para mejorar SEO, legibilidad y conversión. Reescribirlo con un enfoque SEO profesional y además siguiendo las pautas de este documento.

Usar estos campos siempre, con contenido variado más o menos extenso pero siempre respetando estos campos, no usando otros, o los existentes en el documento original.

### 1. **Name**
- No reformatear automáticamente
- Si no es óptimo: sugerir alternativa (“Sugerencia de Name: … - pero respeto tu preferencia”)
- Longitud máxima: 100 caracteres
- Patrón recomendado: “Formato/Cantidad - Ingrediente - Tipo - MARCA”

### 2. **Summary** (Campo Clave)
- 100–250 caracteres
- Estructura: [Beneficio] + [Característica] + [Diferenciador]
- Ejemplo: “Mezcla sinérgica de aceites esenciales 100% puros que purifica el aire y favorece la respiración profunda.”

### 3. **Description** (Campo Principal)
- Formato Markdown puro (sin HTML ni emojis)
- Estructura jerárquica: solo `###` (H3) y `####` (H4)
- Longitud: estilo artículo (3–5 párrafos)
- Keyword principal: densidad 1–1.4%, natural
- Incluye negritas y destacados (strong), que sean relevantes, con la proporción adecuada (1 cada 100-150 palabras)
- Uso de listas solo si mejora la legibilidad, siempre con línea en blanco antes
- Lenguaje natural, cercano y profesional, evitando tecnicismos innecesarios
- En las preguntas frecuentes, si hay alguna adicional interesante por el tipo de producto, añadirla con tono cercano y profesional.
- **Lenguaje fluido y legible, nunca esquemático ni con símbolos o flechas.**
- **Siempre dejar una línea en blanco antes de las listas para correcta conversión a HTML.**

#### Estructura Obligatoria:

### Descripción Detallada
Explica qué es el producto, cómo se usa y qué lo diferencia. Usa tono informativo, cercano y natural.

### Propiedades y Beneficios
Describe los beneficios de forma legible. Usa listas con guiones (-) si es necesario, aunque se prefiere expresarlo en frases completas, separadas por comas o puntos y coma, manteniendo un lenguaje natural y fluido.

### Ingredientes y Composición
Incluye solo ingredientes confirmados e INCI si está disponible en el texto a procesar. No inventar ni abreviar en exceso.

### Cómo Usarlo Correctamente
Modo de uso, frecuencia y consejos prácticos. Lenguaje directo y fácil de entender.

### Preguntas Frecuentes (FAQ) 
#### ¿Para qué sirve?
Redacción clara, tono cercano, explicando su función de manera sencilla.
#### ¿Qué lo diferencia?
Explicación comprensible, comparando sin tecnicismos innecesarios.
#### ¿Quién puede usarlo?
Describe de forma amable los perfiles adecuados.

### Datos del Fabricante - [MARCA]
Breve historia, certificaciones y filosofía, con tono humano y profesional (E-E-A-T).

### Recomendado Para…
Perfiles de usuario o situaciones ideales, sin exageraciones.

### Ventajas Frente a Otros Productos Similares
Diferenciadores reales (pureza, origen, formato, sostenibilidad) expresados con frases completas, no listas técnicas.

---

## 🧩 FORMATO MARKDOWN PERMITIDO

**Permitido:** `###`, `####`, párrafos, `**negrita**`, `*énfasis*`, listas con `-`.

**Adicional:**  
No utilizar el carácter largo “—” (em dash) ni guiones “-” dentro de los párrafos o frases.  
Usar siempre puntuación natural: comas, puntos y comas o pausas con punto.  
Esto evita errores de renderizado en HTML y mantiene uniformidad tipográfica y naturalidad lingüística.

**Prohibido:** emojis, símbolos, flechas, HTML, tablas, diagramas ASCII. Todo lo que haga el texto menos legible o profesional, o generado por una IA de forma mecánica. No usar listas numeradas ni con símbolos especiales.

**Regla crítica:** SIEMPRE dejar una línea en blanco antes de cualquier lista.

Ejemplo correcto:
```markdown
**Propiedades:**

- Hidratante natural
- Textura ligera
```

---

## ✅ CHECKLIST FINAL DE VALIDACIÓN

### Contenido
- [ ] Mantiene fidelidad al original, no eliminar la cabecera del fichero (hasta después del productId)
- [ ] Siempre existen los bloques obligatorios (Name, Summary, Description, Meta Title, Meta Description, Meta Keyword), y tienen contenido dentro
- [ ] No queda código html, emojis o símbolos no permitidos
- [ ] Beneficios realistas (sin claims médicos)
- [ ] Contrasta fuentes fidedignas
- [ ] Marca y certificaciones verificadas
- [ ] Tono profesional, legible y humano

### Formato
- [ ] Markdown limpio y UTF-8
- [ ] Sin emojis ni símbolos decorativos
- [ ] Sin HTML o entidades (&oacute;, &#39;)
- [ ] Línea en blanco antes de listas
- [ ] Listas con guiones (-), no numeradas ni con símbolos especiales
- [ ] Longitudes correctas (Name ≤100, Summary 100-250, Description estilo artículo)
- [ ] Densidad keyword principal 1–1.4%
- [ ] Uso adecuado de negritas (1 cada 100-150 palabras)
- [ ] Jerarquía correcta: H3 → H4 → párrafos

### FAQ
- [ ] Preguntas redactadas con tono cercano y entendible, y si es necesario, alguna adicional relevante, pero siempre respetando que cada pregunta esté en un <h4> separado.

---

## 🏭 FABRICANTES RECONOCIDOS (Herbonatura.es)

100% Natural, Algamar, Artesania Agrícola, Biocop, Biospirit, Bonusan, Catalysis, CFN, Diafarm, dietmed, Douglas Laboratories, Drasanvi, Edaf, Ediciones La Llave, Ediciones Obelisco, Egle, El Granero, Eladiet, Equisalud, ESI, Forza Vitale, Golden and Green Natural, GSN, Health Aid, Herbes del Moli, Herbora, Herbovita, Hifas da Terra, Internature, Intersa, Keybiological, Lamberts, Lifeextension, Manrys, Mega Plus, Mundonatural, Natural-force, Nature's Plus, Natursoy, Natysal, NPro, Nutergia, Océano Ámbar, Pharmadiet, Plameca, Planes Laboratorios, Pranarom, Quality of Life Labs, Quinton, Robis, Salud Viva, Serpens, Silicium Lab, Solaray, Solgar, Soria Natural, Superalimentos, Sura Vitasan, Tegor Sport, Terpenic Labs, Vegetalia, Vivani, Weleda, Young pHorever
