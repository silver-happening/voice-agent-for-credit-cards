import { buildSystemPrompt } from "./prompt";
import type { Profile } from "./types";

export type LlmSettings = {
  enabled: boolean;
  baseUrl: string;
  model: string;
};

export function llmSettings(): LlmSettings & { key: string } {
  const key = process.env.LLM_API_KEY?.trim() ?? "";
  const baseUrl = (process.env.LLM_BASE_URL?.trim() || "https://api.openai.com/v1").replace(/\/$/, "");
  const model = process.env.LLM_MODEL?.trim() || "gpt-4o-mini";
  return { enabled: key.length > 0, baseUrl, model, key };
}

export function publicLlmSettings(): LlmSettings {
  const settings = llmSettings();
  return { enabled: settings.enabled, baseUrl: settings.baseUrl, model: settings.model };
}

type ChatMessage = { role: "system" | "user" | "assistant"; content: string };

export async function completeJson(messages: ChatMessage[]): Promise<{ json: Record<string, unknown>; ms: number } | null> {
  const settings = llmSettings();
  if (!settings.enabled) return null;
  const started = Date.now();
  try {
    const response = await fetch(`${settings.baseUrl}/chat/completions`, {
      method: "POST",
      headers: {
        authorization: `Bearer ${settings.key}`,
        "content-type": "application/json",
      },
      body: JSON.stringify({
        model: settings.model,
        temperature: 0.3,
        max_tokens: 700,
        response_format: { type: "json_object" },
        messages,
      }),
      signal: AbortSignal.timeout(20000),
    });
    if (!response.ok) {
      console.error(`language model request failed: ${response.status}`);
      return null;
    }
    const payload = (await response.json()) as { choices?: { message?: { content?: string } }[] };
    const content = payload.choices?.[0]?.message?.content ?? "";
    const json = parseJson(content);
    if (!json) return null;
    return { json, ms: Date.now() - started };
  } catch (error) {
    console.error(`language model request failed: ${error instanceof Error ? error.name : "Error"}`);
    return null;
  }
}

export function messagesForTurn(history: { role: "user" | "assistant"; content: string }[], profile: Profile, latest: string): ChatMessage[] {
  const prior = history.slice(-12).map((message) => ({ role: message.role, content: message.content }));
  return [
    { role: "system", content: buildSystemPrompt() },
    ...prior,
    { role: "user", content: `Known profile: ${JSON.stringify(profile)}\nLatest utterance: ${latest}` },
  ];
}

export async function reviewCall(transcript: string): Promise<string | null> {
  const settings = llmSettings();
  if (!settings.enabled) return null;
  const result = await completeJson([
    {
      role: "system",
      content:
        "Review this fictional credit-card sales call. Return JSON {\"note\":\"one sentence on whether the specialist pitched from needs, explained fees, handled objections, and avoided promising approval\"}. Do not invent facts.",
    },
    { role: "user", content: transcript.slice(0, 6000) },
  ]);
  const note = result?.json.note;
  return typeof note === "string" ? note.slice(0, 400) : null;
}

function parseJson(content: string): Record<string, unknown> | null {
  const trimmed = content.trim().replace(/^```(?:json)?/i, "").replace(/```$/, "").trim();
  try {
    const value = JSON.parse(trimmed) as unknown;
    if (!value || typeof value !== "object" || Array.isArray(value)) return null;
    return value as Record<string, unknown>;
  } catch {
    return null;
  }
}
