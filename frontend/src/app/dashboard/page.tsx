"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";

import Protected from "@/components/Protected";
import api from "@/lib/api";
import { authStore } from "@/lib/auth";
import { Board, Workspace } from "@/types";

export default function DashboardPage() {
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [boards, setBoards] = useState<Board[]>([]);
  const [workspaceName, setWorkspaceName] = useState("");
  const [boardName, setBoardName] = useState("");
  const [selectedWorkspace, setSelectedWorkspace] = useState<number | null>(null);

  const loadData = async () => {
    const [wRes, bRes] = await Promise.all([
      api.get("/workspaces/"),
      api.get("/boards/"),
    ]);
    const ws = wRes.data.results as Workspace[];
    setWorkspaces(ws);
    setBoards(bRes.data.results as Board[]);
    if (ws.length > 0 && !selectedWorkspace) {
      setSelectedWorkspace(ws[0].id);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const createWorkspace = async (e: FormEvent) => {
    e.preventDefault();
    if (!workspaceName.trim()) return;
    await api.post("/workspaces/", { name: workspaceName });
    setWorkspaceName("");
    await loadData();
  };

  const createBoard = async (e: FormEvent) => {
    e.preventDefault();
    if (!selectedWorkspace || !boardName.trim()) return;
    await api.post("/boards/", { name: boardName, workspace: selectedWorkspace });
    setBoardName("");
    await loadData();
  };

  const logout = () => {
    authStore.clear();
    window.location.href = "/login";
  };

  return (
    <Protected>
      <main className="mx-auto min-h-screen max-w-6xl space-y-6 p-6">
        <header className="flex items-center justify-between">
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <button className="rounded border border-slate-300 px-3 py-1" onClick={logout}>Logout</button>
        </header>

        <section className="rounded bg-white p-4 shadow">
          <h2 className="mb-3 text-xl font-semibold">Create workspace</h2>
          <form onSubmit={createWorkspace} className="flex gap-2">
            <input className="w-full rounded border p-2" placeholder="Workspace name" value={workspaceName} onChange={(e) => setWorkspaceName(e.target.value)} />
            <button className="rounded bg-brand-500 px-4 py-2 text-white" type="submit">Create</button>
          </form>
        </section>

        <section className="rounded bg-white p-4 shadow">
          <h2 className="mb-3 text-xl font-semibold">Create board</h2>
          <form onSubmit={createBoard} className="space-y-2">
            <select className="w-full rounded border p-2" value={selectedWorkspace ?? ""} onChange={(e) => setSelectedWorkspace(Number(e.target.value))}>
              {workspaces.map((w) => (
                <option key={w.id} value={w.id}>{w.name}</option>
              ))}
            </select>
            <div className="flex gap-2">
              <input className="w-full rounded border p-2" placeholder="Board name" value={boardName} onChange={(e) => setBoardName(e.target.value)} />
              <button className="rounded bg-brand-500 px-4 py-2 text-white" type="submit">Create</button>
            </div>
          </form>
        </section>

        <section className="rounded bg-white p-4 shadow">
          <h2 className="mb-3 text-xl font-semibold">Boards</h2>
          <ul className="space-y-2">
            {boards.map((board) => (
              <li key={board.id} className="flex items-center justify-between rounded border p-3">
                <span>{board.name}</span>
                <Link href={`/dashboard/boards/${board.id}`} className="text-brand-600">Open</Link>
              </li>
            ))}
          </ul>
        </section>
      </main>
    </Protected>
  );
}
