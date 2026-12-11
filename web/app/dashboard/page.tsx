import Link from "next/link";

export default function DashboardPage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center gap-4 px-6 py-16">
      <h1 className="text-4xl font-semibold tracking-tight">Dashboard</h1>
      <p className="text-lg leading-relaxed text-muted-foreground">
        Call analytics will appear here in a later phase.
      </p>
      <p className="text-sm">
        <Link className="underline underline-offset-4" href="/">
          Back to Dhwani
        </Link>
      </p>
    </main>
  );
}
