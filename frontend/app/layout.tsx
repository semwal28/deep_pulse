import "./globals.css";

export const metadata = {
  title: "Deep Pulse | AI Dashboard",
  description: "Hardware Digital Twin",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}