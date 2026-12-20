# Auditoría de dependencias — 2026-12-20

**Rama/base inspeccionada:** `main`  
**Commit:** `2cabe8203dcfcc5ef8f7b327f520dcadfcff446e`  
**Evidencia:** GitHub Actions run `50649453860`, job Django checks and test suite `156289232132`.

## Resultado observado

El paso `python -m pip_audit -r requirements.txt` terminó con código 1 e informó 9 vulnerabilidades conocidas en 2 paquetes:

| Paquete fijado | Hallazgos | Versión correctiva indicada por pip-audit |
|---|---:|---|
| Django 5.2.19 | 7 CVE | 5.2.20 |
| Bleach 6.2.0 | 2 GHSA | 6.4.0 |

El log identifica los siguientes avisos:
- Django: CVE-2026-132092, CVE-2026-132809, CVE-2026-115868, CVE-2026-127929, CVE-2026-124827, CVE-2026-119642 y CVE-2026-125673.
- Bleach: GHSA-gj48-438w-jh9v y GHSA-8rfp-98v4-mmr6.

## Corrección preparada

Se abrió [PR #24](https://github.com/MaverickBms/CodeGuard-Pro/pull/24) desde `fix/security-dependencies-2026-12-20`:
- `Django==5.2.19` → `Django==5.2.20`
- `bleach==6.2.0` → `bleach==6.4.0`

La rama principal no se modificó directamente. La primera ejecución tras la actualización de versiones confirmó `pip-audit` limpio y `makemigrations --check --dry-run` sin cambios pendientes. La suite Django ejecutó 420 pruebas, con 2 fallos y 3 errores en contratos de UI/navegación que esperan las composiciones ausentes en `main` y presentes en PR #22. PyInstaller y Electron IPC pasaron; Windows x64 seguía en ejecución en la última consulta. No marcar como resuelta hasta obtener CI completa en el candidato integrado.

## Interpretación

La ejecución CI de PR #23 también heredó estas dependencias porque su rama documental parte del `main` actual. Su fallo de `pip-audit` es una condición preexistente de la base, no un cambio introducido por documentación.

## Criterio de cierre

1. CI del PR #24 verde sobre el head actualizado.
2. Verificar que el lock/instalador use los requisitos corregidos y no copie una versión antigua.
3. Confirmar ausencia de vulnerabilidades conocidas para el conjunto fijado.
4. Registrar fecha, commit y run final.
