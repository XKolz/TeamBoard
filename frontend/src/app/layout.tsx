import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "TeamBoard",
  description: "Collaborative team board",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
