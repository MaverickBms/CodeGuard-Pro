# Quiz del módulo 0.1 — evaluación inicial

**Estado:** borrador editorial; no publicado.  
**Archivo de datos:** `apps/roadmaps/data/quizzes.json`  
**Etapa/módulo:** 0 / 0.1  
**Versión:** 1  
**Umbral propuesto:** 70 %  
**Preguntas:** 15, selección única con corrección automática.

## Propósito

Comprobar comprensión aplicada de las ocho lecciones del módulo 0.1:
- Aprendizaje activo.
- Pensamiento crítico.
- Método Feynman.
- Repetición espaciada.
- Práctica deliberada.
- Resolución de problemas.
- Descomposición de problemas complejos.
- Aprendizaje basado en proyectos.

## Trazabilidad

Cada pregunta incluye:
- objetivo evaluado;
- lección y concepto de referencia;
- fuente bibliográfica tomada del archivo de contenido del módulo;
- opciones con una única respuesta correcta;
- retroalimentación explicativa.

Las preguntas son redacción original del proyecto; no reproducen texto de las publicaciones citadas. Las referencias bibliográficas proceden de `apps/roadmaps/data/contenido_academico_0_1.json`.

## Carga

El archivo ocupa la ruta predeterminada del comando:

```bash
python manage.py cargar_quizzes
```

El comando conserva el estado `borrador`; no publica automáticamente. Para un perfil de prueba, verificar que el quiz queda asociado al módulo 0.1 y que se importan 15 preguntas.

## Revisión necesaria antes de publicar

1. Revisor pedagógico: comprobar cobertura equilibrada, dificultad, distractores, unicidad de respuesta y correspondencia con objetivos.
2. Revisor de fuentes: verificar vigencia y pertinencia de cada referencia; registrar fecha y resultado.
3. Prueba funcional: cargar en una base aislada, comprobar que el usuario final no ve borradores y ejecutar intentos de respuesta correcta/incorrecta.
4. Aprobación editorial: registrar persona revisora, fecha, versión y decisión. Solo entonces cambiar el estado a `publicado`.

## Criterio de aceptación

- 15 o más preguntas trazables y sin placeholders.
- Una sola opción correcta por pregunta.
- Carga idempotente y asociación al módulo correcto.
- El borrador no aparece en vistas de estudiante.
- Revisión pedagógica y editorial documentada antes de publicación.
