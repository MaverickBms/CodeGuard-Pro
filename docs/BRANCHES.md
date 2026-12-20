# Política de ramas — CodeGuard Pro

**Última revisión:** 2026-12-20

## Inventario remoto

| Rama | SHA observado | Propósito | Estado |
|---|---|---|---|
| `main` | `2cabe8203dcfcc5ef8f7b327f520dcadfcff446e` | Código de producto | Predeterminada |
| `documentation` | `60a5bda7d918dde2e20552d0d2bb15e94718cfe4` | Documentación | PR #18 abierto, divergente y no fusionable |
| `feature/arcane-tech-ui` | `4403f1e5b50de6b035f7242ddd89f2b3508d6427` | Identidad visual | PR #22 abierto en borrador |
| `docs/continuity-2026-12-20` | Creada desde `main` | Documentación de continuidad | PR #23 abierto hacia main |
| `fix/security-dependencies-2026-12-20` | Creada desde `main` | Dependencias + migración de metadatos | PR #24 abierto; CI en curso |
| `fix/arcane-ipc-theme-safety` | Creada desde `feature/arcane-tech-ui` | Corrección IPC y persistencia | PR #25 fusionado en feature; commit `4403f1e5` |
| `content/quiz-modulo-0-1` | Creada desde `main` | Quiz trazable módulo 0.1 + importación idempotente | PR #26 abierto; CI pendiente |

Las ramas `release/1.0.0` y `release/1.0.0-final` no aparecen en el inventario remoto consultado. Las referencias históricas a PR #15–#17 y ramas antiguas no deben interpretarse como estado vigente.

## PRs revisados

- [PR #22](https://github.com/MaverickBms/CodeGuard-Pro/pull/22): `feature/arcane-tech-ui` → `main`, abierto en borrador. CI run `46978311256`: Django, Electron, PyInstaller y Windows x64 automatizado en verde. Aún falta aceptación visual/manual y Windows físico.
- [PR #24](https://github.com/MaverickBms/CodeGuard-Pro/pull/24): actualiza Django 5.2.20 y Bleach 6.4.0 e incorpora migración 0007 pendiente; no integrar hasta CI verde.
- [PR #25](https://github.com/MaverickBms/CodeGuard-Pro/pull/25): correcciones IPC/persistencia y Django 5.2.20; **fusionado** en `feature/arcane-tech-ui` (commit `4403f1e5`). PR #22 recibió el nuevo head y tiene CI en cola.
- [PR #26](https://github.com/MaverickBms/CodeGuard-Pro/pull/26): añade `quizzes.json` con 15 preguntas trazables en borrador, test de esquema e idempotencia, y corrige el importador. Pendiente de CI/revisión pedagógica.
- [PR #18](https://github.com/MaverickBms/CodeGuard-Pro/pull/18): `documentation` → `main`, abierto y no mergeable. La comparación indica 20 commits ahead y 245 behind. El diff elimina archivos de producto y raíz, incluidos código Django, tests, CI, LICENSE y configuración. No fusionar hasta reconstruir la documentación sobre el main actual.

## Reglas
1. `main` conserva código, pruebas, configuración y workflows.
2. Las ramas documentales deben partir del `main` vigente y limitarse a documentación.
3. No fusionar por CI verde solamente: revisar diff completo, migraciones, seguridad y aceptación funcional.
4. No borrar ni recrear ramas con trabajo no reconciliado.
5. Todo cambio backend requiere pruebas relevantes, `manage.py check` y `makemigrations --check --dry-run`.
6. Toda evidencia debe identificar commit, fecha, entorno y comando/workflow.
7. Los bloqueos externos o de hardware se mantienen como pendientes explícitos.

## Integración
Crear rama desde base actual → revisar diff → ejecutar checks → documentar evidencia → abrir PR → revisión → integrar. Nunca descartar eliminaciones o commits ajenos sin análisis.
