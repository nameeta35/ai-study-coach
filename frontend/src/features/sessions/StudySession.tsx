import { useEffect, useState } from "react";
import { loadMap, probes, type MentalMap } from "./sessionsApi";

export function StudySession({ id }: { id: string }) {
  const [map, setMap] = useState<MentalMap | "error" | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    loadMap(id, signal).then(
      (data) => {
        if (!signal.aborted) setMap(data);
      },
      () => {
        if (!signal.aborted) setMap("error");
      },
    );
    return () => controller.abort();
  }, [id]);

  return (
    <main>
      <header>Study Coach</header>
      <a href="#">← Article library</a>
      <h1>Kubernetes health checks</h1>
      <h2>Mental map</h2>
      {map === null ? (
        <p role="status">Loading session…</p>
      ) : map === "error" ? (
        <div role="alert">
          Couldn’t load this session.{" "}
          <button onClick={() => location.reload()}>Retry</button>
        </div>
      ) : (
        <ul>
          {probes.map((probe) => (
            <li key={probe}>
              <strong>{probe[0].toUpperCase() + probe.slice(1)} probe</strong>
              <p>{map[probe]}</p>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
