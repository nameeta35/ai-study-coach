import { useState } from "react";
import { startSession } from "./sessionsApi";

export function StartStudy({ articleId }: { articleId: string }) {
  const [key] = useState(() => crypto.randomUUID());
  const [status, setStatus] = useState<"idle" | "pending" | "error">("idle");

  async function start() {
    setStatus("pending");
    try {
      const id = await startSession(articleId, key);
      location.hash = `session=${id}`;
    } catch {
      setStatus("error");
    }
  }

  return (
    <>
      <button disabled={status === "pending"} onClick={start}>
        {status === "pending" ? "Starting…" : "Start Study"}
      </button>
      {status === "error" && (
        <p role="alert">
          Couldn’t start your session. Select Start Study to retry.
        </p>
      )}
    </>
  );
}
