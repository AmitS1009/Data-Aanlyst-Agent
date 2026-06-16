"use client";

import { KeyRound } from "lucide-react";
import { useState } from "react";
import { api } from "@/services/api";
import { useSession } from "@/store/session";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export function AuthPanel() {
  const setToken = useSession((state) => state.setToken);
  const [email, setEmail] = useState("analyst@example.com");
  const [password, setPassword] = useState("ChangeMe12345!");
  const [fullName, setFullName] = useState("Demo Analyst");
  const [error, setError] = useState<string | null>(null);

  async function submit(mode: "login" | "signup") {
    setError(null);
    try {
      const response = await api.post(`/auth/${mode}`, { email, password, full_name: fullName });
      setToken(response.data.access_token);
    } catch (exception: any) {
      setError(exception?.response?.data?.detail ?? "Authentication failed");
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center px-6">
      <Card className="w-full max-w-md p-5">
        <div className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <KeyRound size={18} /> Data Analyst Agents
        </div>
        <div className="space-y-3">
          <Input value={fullName} onChange={(event) => setFullName(event.target.value)} placeholder="Full name" />
          <Input value={email} onChange={(event) => setEmail(event.target.value)} placeholder="Email" />
          <Input value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Password" type="password" />
          {error && <p className="text-sm text-red-500">{error}</p>}
          <div className="flex gap-2">
            <Button className="flex-1" onClick={() => submit("login")}>Login</Button>
            <Button className="flex-1 bg-foreground text-background" onClick={() => submit("signup")}>Signup</Button>
          </div>
        </div>
      </Card>
    </main>
  );
}
