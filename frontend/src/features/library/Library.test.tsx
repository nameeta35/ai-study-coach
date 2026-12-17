import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { Library } from "./Library";

const starter = {
  id: "starter",
  title: "Kubernetes health checks",
  url: "https://kubernetes.io/docs/",
  is_starter: true,
};

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

it("opens starter and saved articles from the library", async () => {
  const saved = {
    ...starter,
    id: "saved",
    title: "Services",
    is_starter: false,
  };
  const request = vi.fn().mockResolvedValue(Response.json([starter, saved]));
  vi.stubGlobal("fetch", request);
  render(<Library />);
  expect(screen.getByRole("status")).toBeDefined();
  const link = await screen.findByRole("link", { name: starter.title });
  expect(request).toHaveBeenCalledWith("/articles", expect.anything());
  expect(link.getAttribute("href")).toBe(starter.url);
  expect(link.getAttribute("target")).toBe("_blank");
  expect(screen.getByText(/Saved ·/)).toBeDefined();
  expect(screen.getAllByRole("link")).toHaveLength(2);
});

it("retries a failed request and handles an empty library", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValueOnce(new Response(null, { status: 503 }))
      .mockResolvedValueOnce(Response.json([])),
  );
  render(<Library />);
  fireEvent.click(await screen.findByRole("button", { name: "Try again" }));
  await screen.findByText("Your library is empty.");
});

it("rejects unsafe article URLs", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValue(
        Response.json([{ ...starter, url: "javascript:alert(1)" }]),
      ),
  );
  render(<Library />);
  await screen.findByRole("alert");
  expect(screen.queryByRole("link")).toBeNull();
});
