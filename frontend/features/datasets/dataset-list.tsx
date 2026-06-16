"use client";

import { useQuery } from "@tanstack/react-query";
import { Database } from "lucide-react";
import { api, Dataset } from "@/services/api";
import { Card } from "@/components/ui/card";

export function DatasetList({ selected, onSelect }: { selected: string[]; onSelect: (ids: string[]) => void }) {
  const { data = [] } = useQuery({
    queryKey: ["datasets"],
    queryFn: async () => (await api.get<Dataset[]>("/datasets")).data
  });

  return (
    <Card className="p-4">
      <div className="mb-3 flex items-center gap-2 text-sm font-semibold">
        <Database size={16} /> Datasets
      </div>
      <div className="space-y-2">
        {data.map((dataset) => (
          <label key={dataset.id} className="flex cursor-pointer items-center gap-3 rounded-md border border-border p-3 text-sm">
            <input
              type="checkbox"
              checked={selected.includes(dataset.id)}
              onChange={(event) =>
                onSelect(event.target.checked ? [...selected, dataset.id] : selected.filter((id) => id !== dataset.id))
              }
            />
            <span className="min-w-0 flex-1 truncate">{dataset.name}</span>
            <span className="text-xs opacity-70">{Math.round(dataset.size_bytes / 1024)} KB</span>
          </label>
        ))}
      </div>
    </Card>
  );
}
