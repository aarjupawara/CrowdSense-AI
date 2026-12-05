# CrowdSense — Phase 6 UI/UX & Design System Implementation Report

**Author**: Senior UI/UX Designer & Frontend Architect  
**Date**: November 2026  
**Component**: Design System, Component Library & User Experience  
**Status**: 100% Implemented & Verified  

---

## 1. CrowdSense Design System Specifications

The CrowdSense design system was constructed to evoke trust, clarity, and sophistication. It avoids generic templates, exaggerated glassmorphism, or distracting animations in favor of high-contrast readability, calm spacing, and thoughtful information hierarchy.

### 1.1 Color Palette
```
Primary Brand:
  - brand-50:  #EFF6FF (Subtle tint for active badges & backgrounds)
  - brand-500: #3B82F6 (Secondary accents)
  - brand-600: #2563EB (Primary button CTA, brand highlight)
  - brand-700: #1D4ED8 (Hover state for primary actions)

Dark Navy Typography:
  - navy-900:  #0F172A (Primary card titles and bold headings)
  - navy-950:  #0A0F1D (Hero headlines, brand logo)

Light Neutral Surfaces:
  - slate-50:  #F8FAFC (Global page background)
  - slate-100: #F1F5F9 (Input backgrounds, secondary chips)
  - slate-200: #E2E8F0 (Card and table borders)
  - slate-500: #64748B (Muted secondary text)

Comfort Status Tier Colors:
  - Comfortable:   #10B981 (Emerald 500)
  - Acceptable:    #F59E0B (Amber 500)
  - Crowded:       #F97316 (Orange 500)
  - Overwhelming:  #EF4444 (Red 500)
  - Prototype:     #7C3AED (Purple 600)
```

---

## 2. Reusable Component Inventory

All components are located under `frontend/src/components/` and exported as modular primitives:

| Component | File Path | Capabilities |
| :--- | :--- | :--- |
| **`Button`** | `components/ui/Button.tsx` | 5 variants (`primary`, `secondary`, `outline`, `ghost`, `danger`), 3 sizes (`sm`, `md`, `lg`), built-in spinner for `isLoading`, left/right icon slots. |
| **`Card`** | `components/ui/Card.tsx` | Composite pattern (`Card`, `CardHeader`, `CardTitle`, `CardDescription`, `CardContent`, `CardFooter`) with subtle borders and shadows. |
| **`Input`** | `components/ui/Input.tsx` | Accessible label binding, error message rendering, helper text, left/right icon slots, focus rings. |
| **`Badge`** | `components/ui/Badge.tsx` | 7 status styles (`primary`, `success`, `warning`, `danger`, `neutral`, `prototype`, `outline`). |
| **`Modal`** | `components/ui/Modal.tsx` | Accessible dialog with backdrop blur, `Escape` key capture, body scroll lock, customizable max widths. |
| **`Skeleton`**| `components/ui/Skeleton.tsx` | Pulse shimmer placeholder for async query loading states. |
| **`ForecastChart`**| `components/charts/ForecastChart.tsx` | Responsive Recharts `ComposedChart` with observation line, prediction point, 80% confidence band, custom tooltip, and freshness footnote. |
| **`ComfortGauge`**| `components/charts/ComfortGauge.tsx` | SVG circular match gauge (0–100) with color-coded status badges and smooth animations. |
| **`MockModeBanner`**| `components/feedback/MockModeBanner.tsx` | Persistent warning header with live/mock toggle to prevent confusion during development or demo. |
| **`EmptyState`**| `components/feedback/EmptyState.tsx` | Friendly dashed card with icon, title, description, and primary CTA. |
| **`ErrorBoundary`**| `components/feedback/ErrorBoundary.tsx` | Class-based error boundary preventing full application crashes upon unexpected runtime exceptions. |

---

## 3. Page Implementations & Key Capabilities

```mermaid
graph TD
    subgraph PublicPages ["Public Pages"]
        Home["Landing Page: Hero, Workflow, Technology, Comparison"]
        Login["Login Page: Form, Argon2 validation, JWT receipt"]
        Register["Register Page: Email, password policy, account init"]
    end

    subgraph ProtectedPages ["Protected Dashboard Pages"]
        Onboarding["Conversational Onboarding: Chatbot, progress, preferences"]
        Dashboard["Personalized Dashboard: Welcome, profile summary, shortcuts"]
        Explore["Destination Explorer: Corridors, search, sensor metadata"]
        Detail["Destination Detail: Horizons 1h-24h, Recharts confidence band"]
        Comfort["Comfort Assessment: Heuristic match gauge, explainable factors"]
        Vision["Crowd Vision: CSRNet upload, head count, density heatmap"]
        Profile["Profile Management: 5 sensory dimensions, provenance"]
        History["History & Feedback: Assessment logs, post-visit feedback modal"]
        Settings["Settings: Credentials update, mock mode toggle, GDPR deletion"]
    end
```

### 3.1 Landing Page (`/`)
- **Headline**: "Find Your Comfortable Place in Every Crowd."
- **Supporting Description**: Clear, transparent explanation of personalized crowd comfort.
- **CTAs**: Primary "Discover Your Crowd Comfort" (navigates to register) and "Explore How It Works" (smooth scroll).
- **Core Sections**:
  1. *Workflow*: 4 clear steps from conversational profiling to quieter-time recommendations.
  2. *Neuroinclusive Comfort*: Sensory space buffers, noise sensitivity, activity-specific tolerances.
  3. *AI Engines*: Dual cards detailing Footfall (XGBoost) and Crowd Vision (CSRNet Prototype).
  4. *Feature Comparison Table*: CrowdSense vs Generic map apps.
  5. *Final CTA*: High-contrast conversion banner.

### 3.2 Conversational Onboarding (`/onboarding`)
- Discovering individual tolerances through structured turn-by-turn dialogue.
- Renders assistant speech bubbles, user replies, and clickable quick-reply option pills.
- Dynamic progress bar tracking completion percentage.
- On completion, renders an inline success banner directing users to their personalized dashboard.

### 3.3 Destination Explorer & Multi-Horizon Forecast (`/explore`, `/destinations/:id`)
- Real-time client-side substring search across Dublin corridors.
- Displays sensor channel IDs, coordinates, and supported forecast horizons.
- Interactive tabbed selector for +1h, +3h, +6h, +12h, and +24h forward horizons.
- Embedded Recharts area visualization showing predicted pedestrians and upper/lower residual quantile bands.
- Prominent footnote explicitly labeling the 2023–2025 historical dataset boundary.

### 3.4 Personalized Comfort Assessment (`/comfort`)
- Allows users to select any verified Dublin corridor, planned visiting time, and activity type.
- Evaluates conditions against their saved comfort profile.
- Displays circular `ComfortGauge` (0–100 match index), verdict, and bulleted transparent reasons.
- Renders recommended alternative time windows with percentage lower footfall deltas.
- Includes a clear disclaimer explaining the heuristic index nature of the score.

### 3.5 Crowd Vision (`/crowd-vision`)
- Drag-and-drop file upload with format and 10MB size validation.
- Instant photo preview with optional base64 density heatmap overlay.
- Head count estimation, density tier, and inference latency.
- High-visibility `PROTOTYPE` badge and research disclaimer.

### 3.6 Profile & Settings (`/profile`, `/settings`)
- Editable sensory tolerances (crowd tolerance, personal space buffer, noise level, visiting times).
- Provenance tracking (e.g. `explicit_answer` vs `user_manual_edit`).
- Natural language executive comfort summary.
- GDPR "Right to Erasure" account deletion with cascading database purge.

---

## 4. Accessibility & Mobile Responsiveness

1. **Responsive Viewport Design**:
   - Desktop: Static sidebar with content container.
   - Mobile: Sliding backdrop drawer toggled via header hamburger icon.
   - Tables and metric cards wrap cleanly to single columns on small viewports.
2. **Keyboard Navigation & ARIA**:
   - Modals listen for `Escape` to close and trap focus.
   - Accessible form labels explicitly linked to input IDs.
   - High-contrast text exceeding WCAG AA minimums (slate-900 / navy-950 on white).
