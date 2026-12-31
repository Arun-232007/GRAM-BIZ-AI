// ============================================================
// Gram-Biz AI — API service layer
// Talks to the FastAPI backend running locally or via VITE_API_URL.
// ============================================================

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000"
const REQUEST_TIMEOUT_MS = 15000

/**
 * Shared fetch wrapper with timeout and readable error messages.
 */
async function apiRequest(path, options = {}) {
  const controller = new AbortController()
  const timeoutId = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS)

  let response
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...options,
      signal: controller.signal,
      headers: {
        ...(options.body ? { "Content-Type": "application/json" } : {}),
        ...(options.headers || {}),
      },
    })
  } catch (networkError) {
    if (networkError?.name === "AbortError") {
      throw new Error(
        `The request to ${path} timed out after ${REQUEST_TIMEOUT_MS / 1000}s.`,
        { cause: networkError }
      )
    }
    throw new Error(
      `Could not reach the Gram-Biz AI server at ${API_URL}. ` +
        `Make sure the backend is running (uvicorn app.main:app --reload).`,
      { cause: networkError }
    )
  } finally {
    window.clearTimeout(timeoutId)
  }

  if (!response.ok) {
    let detail
    try {
      const errorBody = await response.json()
      detail =
        typeof errorBody.detail === "string"
          ? errorBody.detail
          : JSON.stringify(errorBody.detail)
    } catch {
      detail = response.statusText
    }
    throw new Error(detail || `Request to ${path} failed (${response.status}).`)
  }

  return response.json()
}

function apiGet(path) {
  return apiRequest(path, { method: "GET" })
}

function apiPost(path, body) {
  return apiRequest(path, {
    method: "POST",
    body: JSON.stringify(body),
  })
}

function apiDelete(path) {
  return apiRequest(path, { method: "DELETE" })
}

/* =========================================================
   BUSINESS CATEGORY & LANGUAGE MAPPING
   ========================================================= */

const BUSINESS_CATEGORY_MAP = {
  dairy: "Dairy",
  poultry: "Poultry",
  millet: "Food Processing",
  food: "Food Processing",
  tailoring: "Textiles",
  handicraft: "Textiles",
  retail: "Retail",
  other: "Retail",
}

export function toBackendCategory(businessKey) {
  return BUSINESS_CATEGORY_MAP[businessKey] || "Retail"
}

const LANGUAGE_MAP = {
  English: "en",
  Tamil: "ta",
  Hindi: "hi",
}

export function toBackendLanguage(language) {
  return LANGUAGE_MAP[language] || "en"
}

/* =========================================================
   SYSTEM & METADATA
   ========================================================= */

export function checkHealth() {
  return apiGet("/health")
}

export function getMetadataLocations() {
  return apiGet("/metadata/locations")
}

export function getMetadataBusinesses() {
  return apiGet("/metadata/businesses")
}

export function getMetadataSchemes() {
  return apiGet("/metadata/schemes")
}

/* =========================================================
   1. FULL ASSESSMENT & HISTORY  ->  /assessment/
   ========================================================= */

export function getFullAssessment({
  location,
  businessCategory,
  marginCapital,
  language = "en",
  monthlyRevenue = 0,
  monthlyExpenses = 0,
}) {
  return apiPost("/assessment/", {
    location,
    business_category: businessCategory,
    margin_capital: Number(marginCapital) || 0,
    language,
    monthly_revenue: Number(monthlyRevenue) || 0,
    monthly_expenses: Number(monthlyExpenses) || 0,
  })
}

export function getAssessmentHistory(limit = 10, offset = 0, businessCategory = "") {
  const params = new URLSearchParams({
    limit: String(limit),
    offset: String(offset),
  })
  if (businessCategory) {
    params.set("business_category", businessCategory)
  }
  return apiGet(`/assessment/?${params.toString()}`)
}

export function getAssessmentStats() {
  return apiGet("/assessment/stats")
}

export function getAssessmentById(assessmentId) {
  return apiGet(`/assessment/${encodeURIComponent(assessmentId)}`)
}

export function deleteAssessment(assessmentId) {
  return apiDelete(`/assessment/${encodeURIComponent(assessmentId)}`)
}

/* =========================================================
   2. FINANCIAL STRUCTURING  ->  POST /financial/
   ========================================================= */

export function getFinancialStructure({ location, businessCategory, marginCapital, language = "en" }) {
  return apiPost("/financial/", {
    location,
    business_category: businessCategory,
    margin_capital: Number(marginCapital) || 0,
    language,
  })
}

/* =========================================================
   3. BUSINESS / SWOT REPORT  ->  POST /business/
   ========================================================= */

export function getBusinessReport({ location, businessCategory, marginCapital, language = "en" }) {
  return apiPost("/business/", {
    location,
    business_category: businessCategory,
    margin_capital: Number(marginCapital) || 0,
    language,
  })
}

/* =========================================================
   4. CHATBOT  ->  POST /chatbot/
   ========================================================= */

export function askChatbot(message, context = null) {
  return apiPost("/chatbot/", { message, context })
}

/* =========================================================
   5. MONTHLY STARTUP GUIDANCE  ->  POST /monthly-plan/
   ========================================================= */

export function getMonthlyPlan({
  businessCategory,
  location,
  startingCapital,
  monthlyRevenue,
  monthlyExpenses,
  language = "en",
  initialKnowledge = "none",
}) {
  return apiPost("/monthly-plan/", {
    business_category: businessCategory,
    location,
    starting_capital: Number(startingCapital) || 1,
    monthly_revenue: Number(monthlyRevenue) || 1,
    monthly_expenses: Number(monthlyExpenses) || 0,
    language,
    initial_knowledge: initialKnowledge,
  })
}
