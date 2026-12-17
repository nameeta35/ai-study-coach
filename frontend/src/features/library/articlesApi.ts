export interface Article {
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

export async function fetchArticles(signal: AbortSignal): Promise<Article[]> {
  const response = await fetch("/articles", { signal });
  if (!response.ok) throw new Error("Library request failed");
  const data: unknown = await response.json();
  if (!Array.isArray(data) || !data.every(isArticle)) {
    throw new Error("Invalid article data");
  }
  return data;
}
