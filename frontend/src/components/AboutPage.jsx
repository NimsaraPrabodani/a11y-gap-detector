import { Card } from '../ui.jsx'

export default function AboutPage() {
  return (
    <Card className="max-w-3xl space-y-3 leading-relaxed">
      <h2 className="text-lg font-bold">About</h2>
      <p>A11y Gap Detector renders a page in headless Chromium, checks contrast, image descriptions, target size,
        heading structure and form labels, merges the results with axe-core, and scores the page with a transparent weighted formula.</p>
      <p>Only automatically testable rules are checked. The score is not a full WCAG conformance result. AI explanations never change the score.</p>
    </Card>
  )
}
