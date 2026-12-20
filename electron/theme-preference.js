'use strict';

const fs = require('fs');
const path = require('path');

const FILE_NAME = 'ui-preferences.json';

/**
 * Resuelve el directorio de datos de la aplicación. La variable de entorno
 * CODEGUARD_DATA_DIR tiene prioridad para permitir que pruebas y empaquetado
 * usen un directorio controlado (por ejemplo, la aceptación Windows en CI).
 */
function resolveDataDir({ envDataDir, isPackaged, userDataDir, projectDataDir }) {
  const explicit = typeof envDataDir === 'string' ? envDataDir.trim() : '';
  if (explicit) return explicit;
  return isPackaged ? userDataDir : projectDataDir;
}

/**
 * Lee el tema persistido en el perfil. Un archivo ausente, ilegible o con un
 * valor no permitido se degrada al tema claro sin bloquear el arranque.
 */
function readTheme(filePath, allowedThemes, fallback = 'light') {
  try {
    const raw = fs.readFileSync(filePath, 'utf8');
    const parsed = JSON.parse(raw);
    const theme = parsed && parsed.theme;
    if (typeof theme === 'string' && allowedThemes.includes(theme)) return theme;
  } catch (_error) {
    // Sin preferencias previas o archivo corrupto: usar fallback.
  }
  return fallback;
}

/**
 * Guarda el tema de forma atómica. Solo acepta identificadores del catálogo
 * oficial; nunca escribe rutas ni valores proporcionados sin validar.
 */
function writeTheme(filePath, theme, allowedThemes) {
  if (typeof theme !== 'string' || !allowedThemes.includes(theme)) {
    throw new Error('Tema no permitido.');
  }
  const directory = path.dirname(filePath);
  fs.mkdirSync(directory, { recursive: true });
  const payload = JSON.stringify({ theme }, null, 2) + '\n';
  const temporary = `${filePath}.tmp-${process.pid}-${Date.now()}`;
  try {
    fs.writeFileSync(temporary, payload, { mode: 0o600 });
    // El temporal está en el mismo directorio para que rename sea un reemplazo
    // en el mismo volumen. Si el SO no permite el reemplazo, se conserva el
    // archivo anterior y se propaga el error: nunca borrar ni truncar el original.
    fs.renameSync(temporary, filePath);
  } finally {
    try {
      fs.unlinkSync(temporary);
    } catch (_error) {
      // El rename ya movió el archivo o no llegó a crearse.
    }
  }
  return theme;
}

module.exports = { FILE_NAME, readTheme, writeTheme, resolveDataDir };
