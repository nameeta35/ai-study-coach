import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { App } from "./App";

const id = "615bc596-08c6-4a30-8c14-12c9cfbfcab3";
const session = {
  session_id: id,
  mental_map: { startup: "Started?", readiness: "Ready?", liveness: "Alive?" },
};
afterEach(() => {
  cleanup();
  history.replaceState(null, "", "/");
  vi.unstubAllGlobals();
});

it("retries with the same key and restores the map without another POST", async () => {
  const request = vi
    .fn()
    .mockResolvedValueOnce(
      Response.json([
        {
          id: "k8s",
          title: "Kubernetes",
          url: "https://kubernetes.io/",
          is_starter: true,
        },
      ]),
    )
    .mockRejectedValueOnce(new Error("lost response"))
    .mockResolvedValueOnce(Response.json({ session_id: id }))
    .mockImplementation(async () => Response.json(session));
  vi.stubGlobal("fetch", request);
  const view = render(<App />);
  const start = await screen.findByRole("button", { name: "Start Study" });
  fireEvent.click(start);
  await screen.findByRole("alert");
  fireEvent.click(start);
  await screen.findByText("Ready?");
  const key = request.mock.calls[1][1].headers["Idempotency-Key"];
  expect(key).toBeTruthy();
  for (const n of [2, 3])
    expect(request).toHaveBeenNthCalledWith(
      n,
      "/sessions",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ article_id: "k8s" }),
        headers: expect.objectContaining({ "Idempotency-Key": key }),
      }),
    );
  expect(location.hash).toBe(`#session=${id}`);
  view.unmount();
  render(<App />);
  await screen.findByText("Started?");
  screen.getByText("Alive?");
  expect(request).toHaveBeenCalledTimes(5);
  for (const n of [4, 5])
    expect(request).toHaveBeenNthCalledWith(
      n,
      `/sessions/${id}`,
      expect.anything(),
    );
});

it("rejects incomplete maps and provides a way back", async () => {
  history.replaceState(null, "", `/#session=${id}`);
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValue(Response.json({ session_id: id, mental_map: {} })),
  );
  render(<App />);
  await screen.findByRole("alert");
  screen.getByRole("link", { name: /Article library/ });
});
