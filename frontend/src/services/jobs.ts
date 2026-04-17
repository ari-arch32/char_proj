import { JobEvent } from "../utils/types";

export function subscribeToJob(apiBaseUrl: string, jobId: string, onEvent: (event: JobEvent) => void): () => void {
  const source = new EventSource(`${apiBaseUrl}/jobs/${jobId}/sse`);
  source.addEventListener("job_update", (event) => {
    onEvent(JSON.parse((event as MessageEvent<string>).data) as JobEvent);
  });
  source.onerror = () => {
    source.close();
  };
  return () => source.close();
}
