"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { apiBase } from "@/lib/voice/offer";

type Change = { op: "+" | "-"; text: string };
type LogEntry = {
  id: string;
  key: string;
  version: number;
  author: string;
  note: string;
  created_at: string;
  changes: Change[];
};
type Prompt = {
  key: string;
  label: string;
  help: string;
  body: string;
  default: string;
  version: number;
};
type Loaded = {
  available: boolean;
  editable: boolean;
  prompts: Prompt[];
  history: LogEntry[];
  preview: string;
};

const NAME_KEY = "dhwani-editor-name";

export function PromptEditor() {
  const [data, setData] = useState<Loaded | null>(null);
  const [failed, setFailed] = useState(false);
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [notes, setNotes] = useState<Record<string, string>>({});
  const [message, setMessage] = useState<Record<string, string>>({});
  const [name, setName] = useState("");

  const load = useCallback(async () => {
    try {
      const response = await fetch(`${apiBase()}/api/prompts`);
      if (!response.ok) throw new Error("bad status");
      const body = (await response.json()) as Loaded;
      setData(body);
      setDrafts(
        Object.fromEntries(body.prompts.map((item) => [item.key, item.body])),
      );
      setFailed(false);
    } catch {
      setFailed(true);
    }
  }, []);

  useEffect(() => {
    setName(window.localStorage.getItem(NAME_KEY) ?? "");
    void load();
  }, [load]);

  async function save(prompt: Prompt) {
    window.localStorage.setItem(NAME_KEY, name);
    setMessage((current) => ({ ...current, [prompt.key]: "Saving…" }));
    try {
      const response = await fetch(`${apiBase()}/api/prompts/${prompt.key}`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          body: drafts[prompt.key] ?? "",
          note: notes[prompt.key] ?? "",
          author: name,
        }),
      });
      if (!response.ok) {
        const detail = (await response.json().catch(() => null)) as {
          detail?: string;
        } | null;
        setMessage((current) => ({
          ...current,
          [prompt.key]: detail?.detail ?? "Could not save.",
        }));
        return;
      }
      const result = (await response.json()) as { saved: boolean };
      setMessage((current) => ({
        ...current,
        [prompt.key]: result.saved ? "Saved. It is live." : "No change.",
      }));
      setNotes((current) => ({ ...current, [prompt.key]: "" }));
      await load();
    } catch {
      setMessage((current) => ({
        ...current,
        [prompt.key]: "Could not reach the server.",
      }));
    }
  }

  if (failed) return <p role="alert">Prompts are not available right now.</p>;
  if (!data) return <p>Loading prompts…</p>;
  if (!data.available) {
    return <p role="status">Prompts need the database, which is not up.</p>;
  }

  return (
    <div className="flex flex-col gap-8">
      <div className="flex flex-wrap gap-4">
        <label className="flex flex-col gap-1 text-sm font-medium">
          Your name (shown in the change log)
          <input
            value={name}
            onChange={(event) => setName(event.target.value)}
            className="min-h-10 rounded-lg border bg-background px-3 font-normal"
          />
        </label>
      </div>

      {data.prompts.map((prompt) => {
        const draft = drafts[prompt.key] ?? "";
        const dirty = draft.trim() !== prompt.body.trim();
        return (
          <section key={prompt.key} className="flex flex-col gap-2">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h2 className="text-xl font-semibold">{prompt.label}</h2>
              <p className="text-sm text-muted-foreground">
                {prompt.version === 0
                  ? "Built-in text"
                  : `Version ${prompt.version}`}
              </p>
            </div>
            <p className="text-sm text-muted-foreground">{prompt.help}</p>
            <textarea
              aria-label={prompt.label}
              value={draft}
              readOnly={!data.editable}
              rows={prompt.key === "greeting" ? 2 : 14}
              onChange={(event) =>
                setDrafts((current) => ({
                  ...current,
                  [prompt.key]: event.target.value,
                }))
              }
              className="rounded-lg border bg-background p-3 font-mono text-sm leading-relaxed read-only:bg-muted"
            />
            {data.editable ? (
              <div className="flex flex-wrap items-center gap-3">
                <input
                  aria-label={`What changed in ${prompt.label}`}
                  placeholder="What did you change, and why?"
                  value={notes[prompt.key] ?? ""}
                  onChange={(event) =>
                    setNotes((current) => ({
                      ...current,
                      [prompt.key]: event.target.value,
                    }))
                  }
                  className="min-h-10 min-w-64 flex-1 rounded-lg border bg-background px-3 text-sm"
                />
                <button
                  type="button"
                  disabled={!dirty}
                  onClick={() => void save(prompt)}
                  className="min-h-10 rounded-lg bg-foreground px-4 text-sm font-medium text-background disabled:opacity-40"
                >
                  Save and go live
                </button>
                <button
                  type="button"
                  onClick={() =>
                    setDrafts((current) => ({
                      ...current,
                      [prompt.key]: prompt.default,
                    }))
                  }
                  className="min-h-10 rounded-lg border px-4 text-sm"
                >
                  Use built-in text
                </button>
              </div>
            ) : null}
            {message[prompt.key] ? (
              <p role="status" className="text-sm">
                {message[prompt.key]}
              </p>
            ) : null}
          </section>
        );
      })}

      <section className="flex flex-col gap-3">
        <h2 className="text-xl font-semibold">Change log</h2>
        {data.history.length === 0 ? (
          <p role="status" className="text-sm text-muted-foreground">
            No changes yet.
          </p>
        ) : (
          <ul className="flex flex-col gap-3">
            {data.history.map((entry) => (
              <li key={entry.id} className="rounded-xl border bg-card p-4">
                <p className="text-sm">
                  <span className="font-medium">
                    {entry.key} v{entry.version}
                  </span>{" "}
                  by {entry.author} ·{" "}
                  {new Date(entry.created_at).toLocaleString()}
                </p>
                {entry.note ? (
                  <p className="mt-1 text-sm text-muted-foreground">
                    {entry.note}
                  </p>
                ) : null}
                <ul className="mt-2 flex flex-col gap-1 font-mono text-xs">
                  {entry.changes.map((change, index) => (
                    <li
                      key={`${entry.id}-${index}`}
                      className={
                        change.op === "+"
                          ? "text-green-700 dark:text-green-400"
                          : "text-red-700 dark:text-red-400"
                      }
                    >
                      {change.op} {change.text}
                    </li>
                  ))}
                </ul>
              </li>
            ))}
          </ul>
        )}
      </section>

      <details className="rounded-xl border p-4">
        <summary className="cursor-pointer font-medium">
          The full prompt a call starts with
        </summary>
        <pre className="mt-3 max-h-96 overflow-auto whitespace-pre-wrap text-xs leading-relaxed">
          {data.preview}
        </pre>
      </details>

      <p className="text-sm">
        <Link className="underline underline-offset-4" href="/dashboard">
          All calls
        </Link>
      </p>
    </div>
  );
}
