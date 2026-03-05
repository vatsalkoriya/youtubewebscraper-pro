import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Indian Video Behaviour Analyzer",
  description: "AI analysis of public YouTube clips from Indian speakers."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <main className="mx-auto min-h-screen max-w-7xl px-4 py-10 sm:px-6 lg:px-8">{children}</main>
      </body>
    </html>
  );
}
