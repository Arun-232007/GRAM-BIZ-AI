const inrFormatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
})

/**
 * Format a numeric value as Indian Rupees (e.g., ₹1,25,000).
 */
export function formatINR(value) {
  const num = Number(value)
  if (!Number.isFinite(num)) return "₹0"
  return inrFormatter.format(num)
}

/**
 * Trigger a browser download for a JSON object.
 */
export function downloadJson(data, filename) {
  const blob = new Blob([JSON.stringify(data, null, 2)], {
    type: "application/json",
  })
  const url = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(url)
}
