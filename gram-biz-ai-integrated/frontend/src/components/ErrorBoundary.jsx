import { Component } from "react"

class ErrorBoundary extends Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, message: "" }
  }

  static getDerivedStateFromError(error) {
    return {
      hasError: true,
      message: error?.message || "An unexpected error occurred.",
    }
  }

  componentDidCatch(error, errorInfo) {
    console.error("Gram-Biz AI UI error:", error, errorInfo)
  }

  handleReload = () => {
    window.location.reload()
  }

  handleResetData = () => {
    try {
      window.localStorage.removeItem("gramBizAssessmentResult")
      window.localStorage.removeItem("gramBizMonthlyPlan")
    } catch {
      // Ignore storage failures during recovery.
    }
    window.location.reload()
  }

  render() {
    if (!this.state.hasError) {
      return this.props.children
    }

    return (
      <div
        style={{
          minHeight: "100vh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          padding: "24px",
          background: "#f5f7f6",
          fontFamily: "system-ui, -apple-system, sans-serif",
          color: "#1a2e22",
        }}
      >
        <div
          style={{
            maxWidth: "480px",
            width: "100%",
            background: "#ffffff",
            borderRadius: "16px",
            padding: "32px",
            boxShadow: "0 10px 30px rgba(0, 0, 0, 0.08)",
            textAlign: "center",
          }}
        >
          <h1 style={{ fontSize: "22px", marginBottom: "10px" }}>
            Something went wrong
          </h1>
          <p style={{ color: "#4f6256", marginBottom: "20px", lineHeight: 1.5 }}>
            Gram-Biz AI encountered an unexpected issue. You can reload the page
            or clear cached AI results to recover.
          </p>
          {this.state.message && (
            <p
              style={{
                fontSize: "12px",
                background: "#f7f3f3",
                color: "#8f2d2d",
                padding: "10px 12px",
                borderRadius: "8px",
                marginBottom: "20px",
                wordBreak: "break-word",
              }}
            >
              {this.state.message}
            </p>
          )}
          <div style={{ display: "flex", gap: "12px", justifyContent: "center" }}>
            <button
              type="button"
              onClick={this.handleReload}
              style={{
                padding: "10px 18px",
                borderRadius: "10px",
                border: "none",
                background: "#1b5e3a",
                color: "#ffffff",
                cursor: "pointer",
                fontWeight: 600,
              }}
            >
              Reload App
            </button>
            <button
              type="button"
              onClick={this.handleResetData}
              style={{
                padding: "10px 18px",
                borderRadius: "10px",
                border: "1px solid #cbd5cf",
                background: "#ffffff",
                color: "#1a2e22",
                cursor: "pointer",
                fontWeight: 600,
              }}
            >
              Reset Cached Results
            </button>
          </div>
        </div>
      </div>
    )
  }
}

export default ErrorBoundary
