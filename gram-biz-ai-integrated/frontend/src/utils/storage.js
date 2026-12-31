/**
 * Safe localStorage helpers with JSON parsing and error tolerance.
 * Avoids duplicated try/catch blocks across pages and prevents malformed
 * browser storage values from crashing the UI.
 */

export function readStorage(key, fallback = null) {
  try {
    const raw = window.localStorage.getItem(key)
    if (raw === null) return fallback
    return JSON.parse(raw)
  } catch (error) {
    console.error(`Unable to read "${key}" from localStorage:`, error)
    return fallback
  }
}

export function writeStorage(key, value) {
  try {
    window.localStorage.setItem(key, JSON.stringify(value))
    return true
  } catch (error) {
    console.error(`Unable to write "${key}" to localStorage:`, error)
    return false
  }
}

export function removeStorage(key) {
  try {
    window.localStorage.removeItem(key)
    return true
  } catch (error) {
    console.error(`Unable to remove "${key}" from localStorage:`, error)
    return false
  }
}
