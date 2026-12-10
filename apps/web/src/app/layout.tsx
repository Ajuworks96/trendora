import type { Metadata } from "next";
import "./globals.css";
import { ArtworkLightbox } from "@/components/ArtworkLightbox";
import { CreationsProvider } from "@/components/CreationsContext";
import { SiteFooter } from "@/components/SiteFooter";
import { SiteHeader } from "@/components/SiteHeader";

export const metadata: Metadata = {
  title: "TRENDORA — Good ideas deserve great designs.",
  description:
    "Turn your thoughts, photos and favourite moments into something worth sharing.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="flex min-h-screen flex-col bg-[#fafaf7] text-[#171717]">
        <CreationsProvider>
          <SiteHeader />
          <main className="flex-1">{children}</main>
          <SiteFooter />
          <ArtworkLightbox />
        </CreationsProvider>
      </body>
    </html>
  );
}
