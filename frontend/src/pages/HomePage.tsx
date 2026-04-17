import { useEffect, useState } from "react";

import { JobStatusPanel } from "../components/JobStatusPanel";
import { ProjectList } from "../components/ProjectList";
import { UploadForm } from "../components/UploadForm";
import { useAppConfig } from "../context/AppConfigContext";
import { useJobEvents } from "../hooks/useJobEvents";
import { listCharacters, listProjects, uploadScript } from "../services/projects";
import { Character, Project } from "../utils/types";

export function HomePage() {
  const { apiBaseUrl } = useAppConfig();
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);
  const [characters, setCharacters] = useState<Character[]>([]);
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const events = useJobEvents(apiBaseUrl, currentJobId);

  useEffect(() => {
    void listProjects(apiBaseUrl)
      .then((items) => {
        setProjects(items);
        setSelectedProjectId(items[0]?.id ?? null);
      })
      .catch((reason: Error) => setError(reason.message));
  }, [apiBaseUrl]);

  useEffect(() => {
    if (!selectedProjectId) {
      setCharacters([]);
      return;
    }
    void listCharacters(apiBaseUrl, selectedProjectId)
      .then(setCharacters)
      .catch((reason: Error) => setError(reason.message));
  }, [apiBaseUrl, selectedProjectId]);

  async function handleUpload(file: File) {
    if (!selectedProjectId) {
      return;
    }
    setError(null);
    setIsUploading(true);
    try {
      const job = await uploadScript(apiBaseUrl, selectedProjectId, file);
      setCurrentJobId(job.job_id);
    } catch (reason) {
      setError((reason as Error).message);
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <main className="shell">
      <div className="layout">
        <section className="hero hero-grid">
          <div>
            <p className="meta">Character RAG Platform</p>
            <h1>Bootstrap the project flow before real ingestion lands.</h1>
            <p>
              This thin slice wires the FastAPI bootstrap endpoints to a React shell, with a local async job and SSE stream
              standing in for the future worker pipeline.
            </p>
          </div>
          <div className="panel">
            <h2>Project cast</h2>
            {characters.length === 0 ? (
              <p className="meta">Select a project to inspect extracted characters.</p>
            ) : (
              <div className="project-list">
                {characters.map((character) => (
                  <div className="project-card" key={character.id}>
                    <strong>{character.name}</strong>
                    <div className="meta">{character.role}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>

        <section className="content-grid">
          <section className="panel">
            <h2>Projects</h2>
            <ProjectList projects={projects} selectedProjectId={selectedProjectId} onSelect={setSelectedProjectId} />
          </section>

          <section className="panel">
            <h2>Upload a TXT script</h2>
            <p className="meta">The local worker simulates an async ingestion pipeline and emits SSE updates until completion.</p>
            <UploadForm disabled={isUploading || !selectedProjectId} onUpload={handleUpload} />
            {error ? <p className="meta">{error}</p> : null}
            <h2>Job status</h2>
            <JobStatusPanel events={events} />
          </section>
        </section>
      </div>
    </main>
  );
}
