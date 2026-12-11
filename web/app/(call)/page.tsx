import Link from "next/link";

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col justify-center gap-4 px-6 py-16">
      <p className="text-sm font-medium text-muted-foreground">
        HDFC Bank credit cards
      </p>
      <h1 className="text-4xl font-semibold tracking-tight">Dhwani</h1>
      <p className="text-lg leading-relaxed text-muted-foreground">
        Concept prototype of a voice agent that sells HDFC Bank credit cards.
        This is not a live HDFC Bank service.
      </p>
      <p className="text-sm text-muted-foreground">
        The live call arrives in a later phase. The dashboard placeholder is at{" "}
        <Link className="underline underline-offset-4" href="/dashboard">
          /dashboard
        </Link>
        .
      </p>
    </main>
  );
}
