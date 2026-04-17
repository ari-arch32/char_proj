import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import App from "../App";
import { AppConfigProvider } from "../context/AppConfigContext";

class MockEventSource {
  static instances: MockEventSource[] = [];
  listeners = new Map<string, ((event: MessageEvent<string>) => void)[]>();
  onerror: (() => void) | null = null;

  constructor(public url: string) {
    MockEventSource.instances.push(this);
  }

  addEventListener(type: string, listener: (event: MessageEvent<string>) => void) {
    this.listeners.set(type, [...(this.listeners.get(type) ?? []), listener]);
  }

  emit(type: string, data: unknown) {
    for (const listener of this.listeners.get(type) ?? []) {
      listener({ data: JSON.stringify(data) } as MessageEvent<string>);
    }
  }

  close() {}
}

describe("HomePage", () => {
  beforeEach(() => {
    MockEventSource.instances = [];
    vi.stubGlobal("EventSource", MockEventSource);
    vi.stubGlobal(
      "fetch",
      vi.fn((input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input);
        if (url.endsWith("/projects") && !init?.method) {
          return Promise.resolve(
            new Response(
              JSON.stringify([
                { id: "project-1", name: "Prototype Narrative Pack", description: "Demo", created_at: new Date().toISOString() },
              ]),
            ),
          );
        }
        if (url.endsWith("/projects/project-1/characters")) {
          return Promise.resolve(
            new Response(JSON.stringify([{ id: "char-1", name: "Mara Voss", role: "Squad leader" }])),
          );
        }
        if (url.endsWith("/projects/project-1/upload")) {
          return Promise.resolve(new Response(JSON.stringify({ job_id: "job-1" })));
        }
        throw new Error(`Unhandled fetch: ${url}`);
      }),
    );
  });

  it("starts the upload flow and renders SSE updates", async () => {
    const user = userEvent.setup();
    render(
      <AppConfigProvider>
        <App />
      </AppConfigProvider>,
    );

    expect(await screen.findByText("Prototype Narrative Pack")).toBeInTheDocument();

    const input = screen.getByLabelText("Script file");
    await user.upload(input, new File(["Mara\nIon"], "scene.txt", { type: "text/plain" }));
    await user.click(screen.getByRole("button", { name: /upload txt script/i }));

    MockEventSource.instances[0].emit("job_update", {
      job_id: "job-1",
      status: "processing",
      message: "Processing script text.",
      character_count: 0,
      error: null,
    });
    MockEventSource.instances[0].emit("job_update", {
      job_id: "job-1",
      status: "complete",
      message: "Upload processed successfully.",
      character_count: 2,
      error: null,
    });

    expect(await screen.findByText("PROCESSING")).toBeInTheDocument();
    expect(await screen.findByText("Detected characters: 2")).toBeInTheDocument();
  });
});
