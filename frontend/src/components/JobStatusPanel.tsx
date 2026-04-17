import { JobEvent } from "../utils/types";

type JobStatusPanelProps = {
  events: JobEvent[];
};

export function JobStatusPanel({ events }: JobStatusPanelProps) {
  if (events.length === 0) {
    return <p className="meta">No job activity yet. Start an upload to open the SSE stream.</p>;
  }

  return (
    <div className="status-list">
      {events.map((event, index) => (
        <article className={`status-item ${event.status}`} key={`${event.job_id}-${index}`}>
          <strong>{event.status.toUpperCase()}</strong>
          <div>{event.message}</div>
          {event.character_count > 0 ? <div className="meta">Detected characters: {event.character_count}</div> : null}
          {event.error ? <div className="meta">{event.error}</div> : null}
        </article>
      ))}
    </div>
  );
}
