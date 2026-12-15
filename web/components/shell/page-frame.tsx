export function PageFrame({
  title,
  intro,
  children,
}: {
  title: string;
  intro: React.ReactNode;
  children: React.ReactNode;
}) {
  return (
    <main className="dhwani-glow min-h-dvh">
      <div className="mx-auto flex w-full max-w-4xl flex-col gap-6 px-6 py-10 sm:px-10">
        <header className="flex flex-col gap-2 text-white">
          <h1 className="font-display text-5xl leading-[1.05] sm:text-[54px]">
            {title}
          </h1>
          <p className="max-w-2xl leading-relaxed text-white/85">{intro}</p>
        </header>
        {children}
      </div>
    </main>
  );
}
