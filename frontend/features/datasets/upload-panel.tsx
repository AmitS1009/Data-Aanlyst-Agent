"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Upload } from "lucide-react";
import { useState } from "react";
import { api } from "@/services/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

export function UploadPanel() {
  const [file, setFile] = useState<File | null>(null);
  const queryClient = useQueryClient();
  const mutation = useMutation({
    mutationFn: async () => {
      if (!file) return;
      const form = new FormData();
      form.append("file", file);
      await api.post("/datasets", form, { headers: { "Content-Type": "multipart/form-data" } });
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["datasets"] })
  });

  return (
    <Card className="p-4">
      <div className="flex flex-col gap-3">
        <label className="text-sm font-medium">Dataset upload</label>
        <input
          type="file"
          accept=".csv,.xlsx,.json,.parquet"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          className="text-sm"
        />
        <Button onClick={() => mutation.mutate()} disabled={!file || mutation.isPending}>
          <Upload size={16} /> Upload
        </Button>
      </div>
    </Card>
  );
}
