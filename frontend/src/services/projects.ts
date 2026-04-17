import { Character, Project, UploadJob } from "../utils/types";
import { apiRequest } from "./api";

export async function listProjects(apiBaseUrl: string): Promise<Project[]> {
  return apiRequest<Project[]>(`${apiBaseUrl}/projects`);
}

export async function listCharacters(apiBaseUrl: string, projectId: string): Promise<Character[]> {
  return apiRequest<Character[]>(`${apiBaseUrl}/projects/${projectId}/characters`);
}

export async function uploadScript(apiBaseUrl: string, projectId: string, file: File): Promise<UploadJob> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${apiBaseUrl}/projects/${projectId}/upload`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(await response.text());
  }

  return response.json() as Promise<UploadJob>;
}
