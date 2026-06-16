import { create } from "zustand";

type SessionState = {
  token: string | null;
  setToken: (token: string) => void;
  logout: () => void;
};

export const useSession = create<SessionState>((set) => ({
  token: typeof window === "undefined" ? null : localStorage.getItem("daa_access_token"),
  setToken: (token) => {
    localStorage.setItem("daa_access_token", token);
    set({ token });
  },
  logout: () => {
    localStorage.removeItem("daa_access_token");
    set({ token: null });
  }
}));
