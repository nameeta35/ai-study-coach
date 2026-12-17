import { afterEach, expect, it, vi } from "vitest";
import { fetchArticles } from "./articlesApi";

afterEach(() => {
  vi.unstubAllGlobals();
});

it.each([
  { payload: null },
  { payload: {} },
  { payload: [null] },
  { payload: [{ id: "1", title: "Article", url: "https://example.com" }] },
])("rejects malformed article data %j", async ({ payload }) => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json(payload)));
  await expect(fetchArticles(new AbortController().signal)).rejects.toThrow(
    "Invalid article data",
  );
});
