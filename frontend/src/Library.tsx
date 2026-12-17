import { useEffect, useState } from "react";

interface Article {
  id: string;
  title: string;
  url: string;
  is_starter: boolean;
}

function isArticle(value: unknown): value is Article {
  if (!value || typeof value !== "object") return false;
  const article = value as Partial<Article>;
  return (
    typeof article.id === "string" &&
    typeof article.title === "string" &&
    typeof article.is_starter === "boolean" &&
    typeof article.url === "string" &&
    URL.canParse(article.url) &&
    ["http:", "https:"].includes(new URL(article.url).protocol)
  );
}

async function fetchArticles(signal: AbortSignal): Promise<Article[]> {
  const response = await fetch("/articles", { signal });
  if (!response.ok) throw new Error("Library request failed");
  const data: unknown = await response.json();
  if (!Array.isArray(data) || !data.every(isArticle)) {
    throw new Error("Invalid article data");
  }
  return data;
}

export function Library() {
  const [attempt, setAttempt] = useState(0);
  const [articles, setArticles] = useState<Article[] | "error" | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    fetchArticles(signal).then(
      (data) => { if (!signal.aborted) setArticles(data); },
      () => { if (!signal.aborted) setArticles("error"); },
    );
    return () => controller.abort();
  }, [attempt]);

  function retry() {
    setArticles(null);
    setAttempt((count) => count + 1);
  }

  return (
    <main>
      <header>Study Coach</header>
      <h1>Article library</h1>
      {articles === null ? (
        <p role="status">Loading articles…</p>
      ) : articles === "error" ? (
        <div role="alert">
          <p>We couldn’t load your articles.</p>
          <button onClick={retry}>Try again</button>
        </div>
      ) : articles.length === 0 ? (
        <p>Your library is empty.</p>
      ) : (
        <ul>
          {articles.map((article) => (
            <li key={article.id}>
              <small>
                {article.is_starter ? "Starter" : "Saved"} · {new URL(article.url).hostname}
              </small>
              <a href={article.url} target="_blank" rel="noopener noreferrer">
                {article.title} <span aria-hidden="true">↗</span>
              </a>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
