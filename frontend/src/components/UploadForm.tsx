import { FormEvent, useState } from "react";

type UploadFormProps = {
  disabled: boolean;
  onUpload: (file: File) => Promise<void>;
};

export function UploadForm({ disabled, onUpload }: UploadFormProps) {
  const [file, setFile] = useState<File | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) {
      return;
    }
    await onUpload(file);
  }

  return (
    <form className="upload-form" onSubmit={(event) => void handleSubmit(event)}>
      <label>
        Script file
        <input
          className="input"
          accept=".txt"
          disabled={disabled}
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          type="file"
        />
      </label>
      <button className="button" disabled={disabled || !file} type="submit">
        {disabled ? "Uploading..." : "Upload TXT script"}
      </button>
    </form>
  );
}
