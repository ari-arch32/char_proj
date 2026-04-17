import { useEffect, useState } from "react";

import { subscribeToJob } from "../services/jobs";
import { JobEvent } from "../utils/types";

export function useJobEvents(apiBaseUrl: string, jobId: string | null) {
  const [events, setEvents] = useState<JobEvent[]>([]);

  useEffect(() => {
    if (!jobId) {
      setEvents([]);
      return;
    }

    const unsubscribe = subscribeToJob(apiBaseUrl, jobId, (event) => {
      setEvents((current) => [...current, event]);
    });

    return unsubscribe;
  }, [apiBaseUrl, jobId]);

  return events;
}
