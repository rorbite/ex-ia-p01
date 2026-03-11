import type { Metadata } from "next";
import { Geist } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "p01 — News Monitor",
  description: "Sistema de monitoramento de notícias por tema",
};

const navLinks = [
  { href: "/themes", label: "Themes" },
  { href: "/channels", label: "Channels" },
];

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${geistSans.variable} font-sans antialiased`}>
        <div className="flex min-h-screen">
          <aside className="w-60 shrink-0 bg-slate-900 text-slate-200 flex flex-col">
            <div className="px-6 py-5 border-b border-slate-700">
              <Link href="/themes" className="text-xl font-bold tracking-tight text-white">
                P01
              </Link>
              <p className="text-xs text-slate-400 mt-0.5">News Monitor</p>
            </div>
            <nav className="flex-1 px-3 py-4 space-y-1">
              {navLinks.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  className="flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium text-slate-300 hover:bg-slate-800 hover:text-white transition-colors"
                >
                  {link.label}
                </Link>
              ))}
            </nav>
          </aside>
          <main className="flex-1 overflow-auto">{children}</main>
        </div>
      </body>
    </html>
  );
}
