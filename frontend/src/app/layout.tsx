import type { Metadata } from "next";
import "./globals.css";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "USA Universal Search Agent — AI Shopping Intelligence",
  description: "Search, compare, and buy smarter with AI-powered product intelligence across Amazon, Walmart, Best Buy and more.",
  keywords: "AI shopping, product comparison, price tracker, USA stores",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
    <body className="min-h-screen bg-background antialiased bg-grid">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
