import { clip } from "./text";
import { PROFILE_KEYS, emptyProfile, type Profile } from "./types";

const INTEREST_RANK: Record<string, number> = { curious: 1, interested: 2, ready: 3 };

export function mergeProfile(base: Profile, patch: Partial<Profile>): Profile {
  const next: Profile = { ...base };
  for (const key of PROFILE_KEYS) {
    const value = patch[key];
    if (value == null || value === "") continue;
    if (key === "interest_level") {
      next.interest_level = mergeInterest(base.interest_level, value);
      continue;
    }
    if (key === "application_status") {
      next.application_status = value === "started" || base.application_status === "started" ? "started" : value;
      continue;
    }
    if (key === "objections" || key === "top_categories") {
      next[key] = union(base[key], value);
      continue;
    }
    next[key] = clip(value);
  }
  return next;
}

export function mergeInterest(current: string | null, incoming: string | null): string | null {
  if (!incoming) return current;
  if (incoming === "declined") return "declined";
  if (current === "declined" && incoming !== "ready") return current;
  if ((INTEREST_RANK[incoming] ?? 0) >= (INTEREST_RANK[current ?? ""] ?? 0)) return incoming;
  return current;
}

function union(current: string | null, incoming: string): string {
  const items = new Set(
    `${current ?? ""},${incoming}`
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean),
  );
  return [...items].join(", ");
}

export function profileFromRow(row: Record<string, unknown> | undefined): Profile {
  const profile = emptyProfile();
  if (!row) return profile;
  for (const key of PROFILE_KEYS) {
    const value = row[key];
    profile[key] = typeof value === "string" ? value : profile[key];
  }
  if (!profile.application_status) profile.application_status = "none";
  return profile;
}

export function learnedFields(before: Profile, after: Profile): (keyof Profile)[] {
  return PROFILE_KEYS.filter((key) => after[key] && after[key] !== before[key]);
}
