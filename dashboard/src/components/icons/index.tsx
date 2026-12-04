import type * as React from "react"
export function LayoutDashboard({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <rect x="2.25" y="2.75" width="11.5" height="10.5" rx="2" />
        <line x1="7" y1="2.75" x2="7" y2="13.25" />
        <line x1="2.25" y1="9.5" x2="7" y2="9.5" />
        <line x1="7" y1="6.5" x2="13.75" y2="6.5" />
      </g>
    </svg>
  )
}


export function Calendar({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <rect x="2.25" y="3.25" width="11.5" height="10.5" rx="2" />
        <line x1="5.5" y1="1.75" x2="5.5" y2="4.5" />
        <line x1="10.5" y1="1.75" x2="10.5" y2="4.5" />
        <line x1="2.25" y1="7" x2="13.75" y2="7" />
      </g>
    </svg>
  )
}


export function EvidenceBox({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <rect x="1.75" y="2.5" width="12.5" height="3.5" rx="0.8" />
        <rect x="3" y="6" width="10" height="8" rx="0.8" />
        <line x1="6.5" y1="9.25" x2="9.5" y2="9.25" />
      </g>
    </svg>
  )
}


export function ClipboardSearch({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M7.75 14 L5 14 C3.895 14 3 13.105 3 12 L3 4.375 C3 3.616 3.616 3 4.375 3 L5.75 3 L5.75 4.25 L10.25 4.25 L10.25 3 L11.625 3 C12.384 3 13 3.616 13 4.375 L13 7.25" />
        <rect x="5.75" y="1.75" width="4.5" height="2.5" rx="0.8" />
        <path d="M9.25 11.25 A2 2 0 1 1 13.25 11.25 A2 2 0 1 1 9.25 11.25 Z M12.75 12.75 L14.25 14.25" />
      </g>
    </svg>
  )
}


export function Newspaper({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <rect x="2" y="2.75" width="12" height="10.5" rx="2" />
        <rect x="4.25" y="5" width="3.25" height="3.5" rx="0.6" />
        <line x1="9.75" y1="5.25" x2="11.75" y2="5.25" />
        <line x1="9.75" y1="8.25" x2="11.75" y2="8.25" />
        <line x1="4.25" y1="11" x2="11.75" y2="11" />
      </g>
    </svg>
  )
}


export function TrendingUp({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M1.75 12 L6 7.75 L8.75 10.5 L14 5.25" />
        <path d="M10.25 5.25 L14 5.25 L14 9" />
      </g>
    </svg>
  )
}


export function TrendingDown({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M1.75 4 L6 8.25 L8.75 5.5 L14 10.75" />
        <path d="M10.25 10.75 L14 10.75 L14 7" />
      </g>
    </svg>
  )
}


export function Info({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <circle cx="8" cy="8" r="6" />
        <line x1="8" y1="7.25" x2="8" y2="11" />
        <circle cx="8" cy="4.85" r="0.55" fill="currentColor" stroke="none" />
      </g>
    </svg>
  )
}


export function ExternalLink({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M7 2.75 L4.75 2.75 C3.645 2.75 2.75 3.645 2.75 4.75 L2.75 11.25 C2.75 12.355 3.645 13.25 4.75 13.25 L11.25 13.25 C12.355 13.25 13.25 12.355 13.25 11.25 L13.25 9" />
        <line x1="7.5" y1="8.5" x2="13.25" y2="2.75" />
        <path d="M9.25 2.75 L13.25 2.75 L13.25 6.75" />
      </g>
    </svg>
  )
}


export function Search({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <circle cx="7" cy="7" r="4.75" />
        <line x1="10.375" y1="10.375" x2="13.75" y2="13.75" />
      </g>
    </svg>
  )
}


export function Download({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <line x1="8" y1="2.25" x2="8" y2="9.25" />
        <path d="M4.75 6 L8 9.25 L11.25 6" />
        <path d="M2.5 10.5 L2.5 12 C2.5 12.828 3.172 13.5 4 13.5 L12 13.5 C12.828 13.5 13.5 12.828 13.5 12 L13.5 10.5" />
      </g>
    </svg>
  )
}


export function Home({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M3.234 6.15 L6.734 3.286 C7.47 2.683 8.53 2.683 9.266 3.286 L12.766 6.15 C13.231 6.53 13.5 7.098 13.5 7.698 L13.5 11.5 C13.5 12.605 12.605 13.5 11.5 13.5 L4.5 13.5 C3.395 13.5 2.5 12.605 2.5 11.5 L2.5 7.698 C2.5 7.098 2.769 6.53 3.234 6.15 Z" />
        <path d="M6.25 13.5 L6.25 11.2 C6.25 10.537 6.787 10 7.45 10 L8.55 10 C9.213 10 9.75 10.537 9.75 11.2 L9.75 13.5" />
      </g>
    </svg>
  )
}


export function Alert({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M9.311 4.36 L13.012 11.022 C13.567 12.021 12.844 13.25 11.701 13.25 L4.299 13.25 C3.156 13.25 2.433 12.021 2.988 11.022 L6.689 4.36 C7.26 3.332 8.74 3.332 9.311 4.36 Z" />
        <line x1="8" y1="6.25" x2="8" y2="8.75" />
        <circle cx="8" cy="10.9" r="0.55" fill="currentColor" stroke="none" />
      </g>
    </svg>
  )
}


export function BarChart({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <rect x="2.25" y="8.5" width="2" height="5" rx="0.6" />
        <rect x="7" y="2.5" width="2" height="11" rx="0.6" />
        <rect x="11.75" y="5.5" width="2" height="8" rx="0.6" />
      </g>
    </svg>
  )
}


export function HandHoldingHeart({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M3.98 10.99 L3.96 10.84 L3.87 10.7 L3.75 10.6 L3.6 10.5 L2.17 10.5 L1.99 10.6 L1.85 10.71 L1.78 10.84 L1.75 10.99 L1.75 13.23 L1.79 13.42 L1.91 13.57 L2.05 13.65 L2.17 13.625 L3.56 13.625 L3.73 13.63 L3.88 13.51 L3.95 13.4 L4 13.25 L4 10.99 Z" />
        <path d="M3.98 13.23 L4.02 13.4 L4.1 13.53 L4.22 13.62 L4.36 13.625 L8.03 13.625 L11.6 12.77 L13.74 11.86 L13.84 11.8 L14 11.67 L14.14 11.46 L14.22 11.26 L14.25 11.03 L14.23 10.82 L14.18 10.66 L14.09 10.5 L14 10.39 L13.88 10.28 L13.69 10.18 L13.54 10.13 L13.35 10.1 L13.1 10.13 L9.66 10.91 L9.64 10.89 L9.65 10.86 L9.84 10.73 L9.98 10.59 L10.08 10.44 L10.15 10.29 L10.23 9.99 L10.21 9.64 L10.16 9.48 L10.08 9.32 L9.98 9.17 L9.84 9.03 L9.65 8.9 L9.49 8.83 L9.31 8.78 L9.13 8.75 L6.28 8.75 L5.99 8.8 L5.76 8.89 L5.6 8.98 L5.44 9.1 L4.1 10.43 L4.03 10.54 L3.99 10.65 L3.98 10.97" />
        <path d="M7.55 11 L9.625 10.875" />
        <path d="M8.25 7.188 C7 6.438 5.25 5.188 5.25 3.438 C5.25 2.513 5.95 1.813 6.825 1.813 C7.475 1.813 7.975 2.188 8.25 2.737 C8.525 2.188 9.025 1.813 9.675 1.813 C10.55 1.813 11.25 2.513 11.25 3.438 C11.25 5.188 9.5 6.438 8.25 7.188 Z" />
      </g>
    </svg>
  )
}


export function Lightbulb({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M6.25 9.25 C6.25 8.6 5.8 8.1 5.25 7.6 C4.45 6.9 4 6.4 4 5.75 A4 4 0 0 1 12 5.75 C12 6.4 11.55 6.9 10.75 7.6 C10.2 8.1 9.75 8.6 9.75 9.25" />
        <line x1="6" y1="11.75" x2="10" y2="11.75" />
        <line x1="7" y1="14.25" x2="9" y2="14.25" />
      </g>
    </svg>
  )
}


export function MilestoneFlag({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M5.5 2 L11.149 2 C11.794 2 12.153 2.746 11.75 3.25 L10.75 4.5 L11.75 5.75 C12.153 6.254 11.794 7 11.149 7 L5.5 7 L5.5 2 Z" />
        <line x1="5.5" y1="2" x2="5.5" y2="9.75" />
        <path d="M5.924 9.924 L7.326 11.326 C7.56 11.56 7.56 11.94 7.326 12.174 L5.924 13.576 C5.69 13.81 5.31 13.81 5.076 13.576 L3.674 12.174 C3.44 11.94 3.44 11.56 3.674 11.326 L5.076 9.924 C5.31 9.69 5.69 9.69 5.924 9.924 Z" />
      </g>
    </svg>
  )
}


export function Globe({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <circle cx="8" cy="8" r="6" />
        <line x1="2" y1="8" x2="14" y2="8" />
        <ellipse cx="8" cy="8" rx="2.5" ry="6" />
      </g>
    </svg>
  )
}


export function Play({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <path d="M6.537 3.728 L11.924 7.156 C12.542 7.549 12.542 8.451 11.924 8.844 L6.537 12.272 C5.871 12.696 5 12.217 5 11.428 L5 4.572 C5 3.783 5.871 3.304 6.537 3.728 Z" />
      </g>
    </svg>
  )
}


export function ArrowRight({ size = 24, ...props }: React.SVGProps<SVGSVGElement> & { size?: number }) {
  return (
    <svg width={size} height={size} xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}>
      <g>
        <line x1="2.75" y1="8" x2="13.25" y2="8" />
        <path d="M8.5 3.25 L13.25 8 L8.5 12.75" />
      </g>
    </svg>
  )
}


