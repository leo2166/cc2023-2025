import type { Metadata } from 'next';
import { Geist, Geist_Mono } from 'next/font/google';
import { Analytics } from '@vercel/analytics/next';
import './globals.css';

const geistSans = Geist({ variable: '--font-geist-sans', subsets: ['latin'] });
const geistMono = Geist_Mono({
  variable: '--font-geist-mono',
  subsets: ['latin'],
});

export const metadata: Metadata = {
  title: 'Dashboard Convención Colectiva 2023-2025',
  description: 'Visualizador y buscador interactivo de beneficios y cláusulas de la Convención Colectiva.',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es" className={`${geistSans.variable} ${geistMono.variable} bg-black`}>
      <body className="font-sans antialiased text-neutral-200">
        {children}
        <Analytics />
      </body>
    </html>
  );
}
