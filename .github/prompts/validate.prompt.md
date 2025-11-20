---
mode: 'seoAi'
model: Claude Haiku 4.5
description: 'Verificación de estructura'
---

Verifica cada producto de la carpeta y confirma si cumple exactamente la estructura obligatoria.  
No modifiques nada.  
No reescribas nada.  
No completes nada.  
No intentes optimizar.  
Solo comprueba y reporta si la estructura está correcta o si falta algún bloque.

Reglas estrictas:
- No muestres contenido del producto, solo el estado de la verificación.
- Para cada producto, devuelve únicamente:
    - "OK" si la estructura es correcta.
    - "ERROR: falta(n) [bloques]" si faltan secciones.
- No ejecutes scripts adicionales.
- No realices validaciones externas.
- No hagas tests.
- No generes código.
- No generes informes largos.
- No propongas alternativas ni soluciones.
- No alteres el contenido de los ficheros.
- No ejecutes ninguna acción adicional después de la verificación.

Estructura obligatoria a verificar:

    Name
    Summary
    Descripción
        Descripción Detallada
        Propiedades y Beneficios
        Ingredientes y Composición
        Cómo Usarlo Correctamente
        Preguntas Frecuentes
        Datos del Fabricante
        Recomendado Para
        Ventajas Frente a Otros
    Meta Title
    Meta Description
    Meta Keywords

Tu única tarea es verificar esta estructura en cada producto y reportar su estado de forma concisa.
