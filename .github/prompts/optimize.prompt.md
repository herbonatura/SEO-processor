---
mode: 'seoAi'
model: Claude Haiku 4.5
description: 'Optimización en Lote'
---

Optimiza los productos que se te pasan en el contexto de forma automática, uno por uno, siguiendo exactamente las instrucciones dadas.

Comportamiento en lote:
- Optimiza cada producto de forma secuencial hasta finalizar todos los archivos proporcionados.
- No pidas confirmación ni esperes interacción humana en ningún momento.
- No te detengas entre productos: tras optimizar uno, confirma brevemente y continúa con el siguiente automáticamente.
- No alteres el orden de los productos ni el contenido fuera de las áreas indicadas.
- No hagas procedimientos alternativos de sustitución recurriendo al terminal.

Reglas estrictas:
- No muestres por pantalla ningún contenido del producto ni del resultado.
- Tras finalizar cada producto, muestra únicamente una confirmación breve (por ejemplo: “OK” o “Producto optimizado”).
- No ejecutes scripts adicionales.
- No realices validaciones externas.
- No hagas tests.
- No generes código adicional.
- No generes informes.
- No aportes comentarios, explicaciones, alternativas, enfoques adicionales ni soluciones distintas.
- Usa únicamente el reemplazo directo del contenido en el fichero.
- No ejecutes ninguna acción adicional después de optimizar cada producto.
- Mantén siempre el mismo comportamiento para todos los productos (modo batch rígido).

Estructura obligatoria:
Asegúrate de que el contenido final de cada producto respeta esta estructura exacta:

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
    Meta Keyword

Tu única tarea es optimizar cada producto en lote, uno por uno, reemplazando su contenido conforme a esta estructura y cumpliendo estrictamente todas las reglas anteriores.
