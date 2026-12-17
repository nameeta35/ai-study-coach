import { useEffect, useState } from "react";
import { Library } from "./features/library/Library";
import { StudySession } from "./features/sessions/StudySession";

function currentSession() {
  return new URLSearchParams(location.hash.slice(1)).get("session");
}

export function App() {
  const [id, setId] = useState(currentSession);
  useEffect(() => {
    const navigate = () => setId(currentSession());
    window.addEventListener("hashchange", navigate);
    return () => window.removeEventListener("hashchange", navigate);
  }, []);
  return id ? <StudySession key={id} id={id} /> : <Library />;
}
