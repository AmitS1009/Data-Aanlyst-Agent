"use client";

import { Moon, SunMedium } from "lucide-react";
import { useTheme } from "next-themes";
import { useState } from "react";
import { AuthPanel } from "@/features/auth/auth-panel";
import { AnalysisChat } from "@/features/chat/analysis-chat";
import { DatasetList } from "@/features/datasets/dataset-list";
import { UploadPanel } from "@/features/datasets/upload-panel";
import { Button } from "@/components/ui/button";
import { useSession } from "@/store/session";

export default function Home() {
  const [selected, setSelected] = useState<string[]>([]);
  const { setTheme, resolvedTheme } = useTheme();
  const token = useSession((state) => state.token);
  const logout = useSession((state) => state.logout);
  if (!token) return <AuthPanel />;
  return (
    <main className="min-h-screen">
      <header className="border-b border-border">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div>
            <h1 className="text-xl font-semibold">Data Analyst Agents</h1>
            <p className="text-sm opacity-70">Autonomous multi-agent data analysis</p>
          </div>
          <div className="flex items-center gap-2">
            <Button className="bg-foreground text-background" onClick={logout}>Logout</Button>
            <Button className="h-9 w-9 px-0" onClick={() => setTheme(resolvedTheme === "dark" ? "light" : "dark")} aria-label="Toggle theme">
              {resolvedTheme === "dark" ? <SunMedium size={16} /> : <Moon size={16} />}
            </Button>
          </div>
        </div>
      </header>
      <div className="mx-auto grid max-w-7xl gap-4 px-6 py-6 lg:grid-cols-[360px_1fr]">
        <aside className="space-y-4">
          <UploadPanel />
          <DatasetList selected={selected} onSelect={setSelected} />
        </aside>
        <section>
          <AnalysisChat datasetIds={selected} />
        </section>
      </div>
    </main>
  );
}
