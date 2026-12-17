import { Component } from 'react'

/** Shows a message instead of a blank page if rendering crashes. */
export class ErrorBoundary extends Component {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  render() {
    if (!this.state.failed) return this.props.children
    return (
      <div role="alert" className="p-6 text-center">
        <p className="mb-3">Something went wrong.</p>
        <button className="underline" onClick={() => window.location.reload()}>
          Reload the page
        </button>
      </div>
    )
  }
}
