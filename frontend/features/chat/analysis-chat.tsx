"use client";

import { useMutation } from "@tanstack/react-query";
import { Activity, Bot, Send } from "lucide-react";
import { useEffect, useState } from "react";
import { api, API_BASE_URL, AnalysisJob } from "@/services/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

export function AnalysisChat({ datasetIds }: { datasetIds: string[] }) {
  const [question, setQuestion] = useState("Find sales trends and create charts");
  const [job, setJob] = useState<AnalysisJob | null>(null);
  const [events, setEvents] = useState<string[]>([]);
  const mutation = useMutation({
    mutationFn: async () =>
      (await api.post<AnalysisJob>("/analysis", { question, dataset_ids: datasetIds })).data,
    onSuccess: setJob
  });

  useEffect(() => {
    if (!job) return;
    const token = localStorage.getItem("daa_access_token");
    const source = new EventSource(`${API_BASE_URL}/analysis/${job.id}/stream?token=${token ?? ""}`);
    source.addEventListener("status", (event) => {
      const payload = JSON.parse((event as MessageEvent).data);
      setEvents((items) => [`${new Date().toLocaleTimeString()} ${payload.status}`, ...items].slice(0, 20));
      if (["succeeded", "failed", "needs_approval"].includes(payload.status)) {
        api.get<AnalysisJob>(`/analysis/${job.id}`).then((response) => setJob(response.data));
        source.close();
      }
    });
    return () => source.close();
  }, [job?.id]);

  return (
    <Card className="p-4">
      <div className="mb-3 flex items-center gap-2 text-sm font-semibold">
        <Bot size={16} /> Conversational analysis
      </div>
      <textarea
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        className="min-h-28 w-full rounded-md border border-border bg-background p-3 text-sm outline-none ring-accent/40 focus:ring-2"
      />
      <div className="mt-3 flex items-center justify-between gap-3">
        <span className="text-xs opacity-70">{datasetIds.length} dataset selected</span>
        <Button disabled={!datasetIds.length || mutation.isPending} onClick={() => mutation.mutate()}>
          <Send size={16} /> Run
        </Button>
      </div>
      {job && (
        <div className="mt-4 space-y-4">
          <div className="flex items-center gap-2 text-sm"><Activity size={16} /> {job.status}</div>
          <div className="grid gap-2 text-xs opacity-80">{events.map((item) => <div key={item}>{item}</div>)}</div>
          {job.result?.summary && <p className="rounded-md bg-muted p-3 text-sm">{job.result.summary}</p>}
          <div className="space-y-3" dangerouslySetInnerHTML={{ __html: (job.result?.charts ?? []).join("") }} />
        </div>
      )}
    </Card>
  );
}
