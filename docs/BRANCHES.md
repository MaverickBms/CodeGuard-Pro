# Política de ramas — CodeGuard Pro

**Última revisión del inventario remoto:** 2026-12-20  
**Repositorio:** https://github.com/MaverickBms/CodeGuard-Pro

## Inventario remoto observado

| Rama | SHA observado | Función | Estado |
|---|---|---|---|
| `main` | `2cabe8203dcfcc5ef8f7b327f520dcadfcff446e` | Aplicación y código fuente | Rama predeterminada |
| `documentation` | `60a5bda7d918dde2e20552d0d2bb15e94718cfe4` antes de esta actualización | Documentación, matrices y decisiones | PR #18 abierto hacia `main` |
| `feature/arcane-tech-ui` | `c21bc317f416d5eb0fe90e2e7ae8a8ddb2737802` | Identidad visual Arcane Tech | PR #22 abierto en borrador hacia `main` |

**Importante:** en el inventario consultado no aparecen `release/1.0.0-final` ni `release/1.0.0`. Tampoco aparecen las ramas históricas citadas en versiones anteriores de este documento. No recrear ni eliminar ramas por inferencia; primero recuperar sus PR/commits y comprobar si su trabajo fue integrado.

## Pull requests observados

| PR | Rama origen → destino | Estado | Decisión |
|---|---|---|---|
| [#22](https://github.com/MaverickBms/CodeGuard-Pro/pull/22) | `feature/arcane-tech-ui` → `main` | Abierto, borrador; CI reciente verde | Mantener abierto hasta confirmar pruebas Django, aceptación visual y migración. |
| [#18](https://github.com/MaverickBms/CodeGuard-Pro/pull/18) | `documentation` → `main` | Abierto; GitHub reporta no mergeable | No fusionar hasta revisar el diff completo. El diff observado incluye eliminaciones de archivos raíz como `.editorconfig`, `.env.example`, workflow CI, `.gitignore`, `CONTRIBUTING.md` y `CodeGuardServer.spec`; deben tratarse como riesgo de integración, no como limpieza aprobada. |

## Política de trabajo

1. `main` contiene código de producto, pruebas, configuración y workflows.
2. `documentation` contiene documentación técnica y de producto. Los cambios deben limitarse a documentación, salvo que un cambio de estructura sea explícitamente necesario y revisado.
3. Las ramas feature deben tener alcance acotado y PR hacia la rama destino acordada.
4. No fusionar PRs por tener CI verde solamente: revisar diff, migraciones, checks, seguridad y aceptación funcional.
5. No usar force-push, borrar ramas ni recrear ramas de release sin reconciliar historial y PRs.
6. Los cambios de backend requieren pruebas relevantes, `manage.py check` y `makemigrations --check --dry-run`.
7. Toda afirmación de validación debe indicar commit, entorno, fecha y comando/workflow.
8. Si una validación depende de hardware físico o servicios no disponibles, mantenerla como pendiente y documentar el bloqueo.

## Procedimiento de integración

- Actualizar la rama de trabajo desde la base acordada.
- Revisar `git diff --stat` y el diff completo; inspeccionar especialmente eliminaciones, migraciones y archivos de seguridad.
- Ejecutar CI y pruebas locales aplicables.
- Resolver conflictos sin descartar trabajo ajeno.
- Actualizar `CHANGELOG.md`, estado de ejecución y matrices.
- Solicitar revisión; fusionar solo cuando el alcance y la evidencia estén completos.

## Historial

Las referencias a PR #15, #16, #17 y ramas release de documentos anteriores corresponden a una instantánea histórica. Su estado actual debe consultarse directamente en GitHub antes de actuar.
