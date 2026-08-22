import type { ReactNode } from 'react'

export const metadata = {
  title: 'STARK X',
  description: 'Personal AI operating system prototype',
}

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
