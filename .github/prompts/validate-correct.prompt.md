---
mode: 'seoAi'
model: Claude Haiku 4.5
description: 'Verificación exhaustiva con autocorrección estructural'
---

Verifica exhaustivamente la estructura de todos los ficheros que te paso en el contexto y corrige sobre la marcha cualquier elemento que no cumpla la estructura obligatoria.  
Debes revisar cada fichero uno a uno, sin omitir ninguno ni añadir ninguno más, sin resumir y sin avanzar hasta finalizar completamente el fichero actual.

Comportamiento obligatorio:
- Identifica toda la lista de ficheros del lote.
- Recorre cada fichero en orden secuencial.
- No puedes saltarte ningún fichero.
- No declares el lote finalizado hasta haber revisado y corregido absolutamente todos los ficheros.
- Si algún fichero no cumple la estructura, debes corregirlo inmediatamente antes de pasar al siguiente.

Normas de verificación y corrección:
1. Verifica si el fichero cumple exactamente la estructura.  
2. Si faltan bloques, **debes generar y completar los bloques que falten**, aunque estén vacíos originalmente.  
3. Si un bloque existe pero está mal ubicado, **reestrúcturalo al lugar correcto**.  
4. Si la jerarquía no coincide exactamente, **reordénala para que cumpla la estructura**.  
5. Si algún bloque aparece duplicado, **debes dejar solo uno en su posición correcta**.  
6. No elimines contenido válido; solo reorganízalo o complétalo cuando sea necesario.

Salida obligatoria por fichero:
- Si el fichero estaba correcto desde el inicio
