import type { SVGProps } from 'react'

type BrandMarkProps = SVGProps<SVGSVGElement> & { size?: number }

export function BrandMark({ size = 34, ...props }: BrandMarkProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 48 48"
      fill="none"
      aria-hidden="true"
      {...props}
    >
      <path d="M24 3.75 40.25 13.1v18.7L24 41.25 7.75 31.8V13.1L24 3.75Z" stroke="currentColor" strokeOpacity=".42" strokeWidth="1.25" />
      <path d="m24 10.1 10.75 6.2v12.4L24 34.9l-10.75-6.2V16.3L24 10.1Z" fill="url(#brand-gradient)" />
      <path d="m18.15 26.95 5.85-10.1 5.85 10.1h-4.1L24 23.9l-1.75 3.05h-4.1Z" fill="#171321" fillOpacity=".88" />
      <path d="m24 34.9 10.75-6.2" stroke="#fff" strokeOpacity=".58" strokeWidth="1.1" />
      <defs>
        <linearGradient id="brand-gradient" x1="13.25" y1="10.1" x2="35.2" y2="35.2" gradientUnits="userSpaceOnUse">
          <stop stopColor="#E1C8FF" />
          <stop offset=".52" stopColor="#83DCC8" />
          <stop offset="1" stopColor="#D8DF86" />
        </linearGradient>
      </defs>
    </svg>
  )
}
