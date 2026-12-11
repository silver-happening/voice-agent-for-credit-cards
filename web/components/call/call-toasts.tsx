export function CallToasts({ messages }: { messages: string[] }) {
  if (messages.length === 0) return null;
  return (
    <div className="flex flex-col gap-2">
      {messages.map((message, index) => (
        <p
          key={`${index}-${message}`}
          className="rounded-lg border bg-secondary px-3 py-2 text-sm"
          role="status"
        >
          {message}
        </p>
      ))}
    </div>
  );
}
