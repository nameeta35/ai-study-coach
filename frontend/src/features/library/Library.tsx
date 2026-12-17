import { useEffect, useState } from "react";
import { StartStudy } from "../sessions/StartStudy";
import { fetchArticles, type Article } from "./articlesApi";

export function Library() {
  const [attempt, setAttempt] = useState(0);
  const [articles, setArticles] = useState<Article[] | "error" | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    fetchArticles(signal).then(
      (data) => {
        if (!signal.aborted) setArticles(data);
      },
      () => {
        if (!signal.aborted) setArticles("error");
      },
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
                {article.is_starter ? "Starter" : "Saved"} ·{" "}
                {new URL(article.url).hostname}
              </small>
              <a href={article.url} target="_blank" rel="noopener noreferrer">
                {article.title} <span aria-hidden="true">↗</span>
              </a>
              {article.is_starter && <StartStudy articleId={article.id} />}
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
