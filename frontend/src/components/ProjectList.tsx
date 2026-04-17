import { Project } from "../utils/types";

type ProjectListProps = {
  projects: Project[];
  selectedProjectId: string | null;
  onSelect: (projectId: string) => void;
};

export function ProjectList({ projects, selectedProjectId, onSelect }: ProjectListProps) {
  return (
    <div className="project-list">
      {projects.map((project) => (
        <button
          className={`project-card ${selectedProjectId === project.id ? "selected" : ""}`}
          key={project.id}
          onClick={() => onSelect(project.id)}
          type="button"
        >
          <strong>{project.name}</strong>
          <div className="meta">{project.description || "No description yet."}</div>
        </button>
      ))}
    </div>
  );
}
