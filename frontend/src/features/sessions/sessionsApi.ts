const sessionId = /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i;
export const probes = ["startup", "readiness", "liveness"] as const;
export type MentalMap = Record<(typeof probes)[number], string>;

export async function startSession(
  articleId: string,
  key: string,
): Promise<string> {
  const response = await fetch("/sessions", {
    method: "POST",
    headers: { "Content-Type": "application/json", "Idempotency-Key": key },
    body: JSON.stringify({ article_id: articleId }),
  });
  if (!response.ok) throw new Error("Session creation failed");
  const { session_id: id } = await response.json();
  if (typeof id !== "string" || !sessionId.test(id))
    throw new Error("Invalid session ID");
  return id;
}

export async function loadMap(
  id: string,
  signal: AbortSignal,
): Promise<MentalMap> {
  if (!sessionId.test(id)) throw new Error("Invalid session ID");
  const response = await fetch(`/sessions/${id}`, { signal });
  if (!response.ok) throw new Error("Session unavailable");
  const { session_id, mental_map } = await response.json();
  if (
    session_id !== id ||
    !probes.every(
      (p) => typeof mental_map?.[p] === "string" && mental_map[p].trim(),
    )
  ) {
    throw new Error("Invalid session content");
  }
  return mental_map;
}
