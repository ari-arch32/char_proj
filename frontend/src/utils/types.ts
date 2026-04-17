export type Project = {
  id: string;
  name: string;
  description: string;
  created_at: string;
};

export type Character = {
  id: string;
  name: string;
  role: string;
};

export type UploadJob = {
  job_id: string;
};

export type JobEvent = {
  job_id: string;
  status: "pending" | "processing" | "complete" | "failed";
  message: string;
  character_count: number;
  error: string | null;
};
