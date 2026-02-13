import Link from "next/link";

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-4xl flex-col items-center justify-center gap-6 p-6 text-center">
      <h1 className="text-4xl font-bold">TeamBoard</h1>
      <p className="text-slate-600">Project management for teams with boards and tasks.</p>
      <div className="flex gap-4">
        <Link href="/login" className="rounded bg-brand-500 px-4 py-2 text-white">Login</Link>
        <Link href="/register" className="rounded border border-slate-300 px-4 py-2">Register</Link>
      </div>
    </main>
  );
}
