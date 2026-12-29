import type { Metadata, Viewport } from "next";
import "@fontsource/marcellus";
import "@fontsource-variable/hanken-grotesk";
import "@fontsource-variable/newsreader/wght-italic.css";
import "./globals.css";
export const metadata: Metadata = { title: "ADARA | Every Gift Carries a Story", description: "Premium Indian gift boxes for weddings, companies, festivals and family, each with a card in your words." };
export const viewport: Viewport = { themeColor: "#4A1C40", width: "device-width", initialScale: 1 };
export default function Layout({ children }: { children: React.ReactNode }) { return <html lang="en-IN"><body>{children}</body></html>; }
