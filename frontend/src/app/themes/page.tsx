"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { getThemes, deleteTheme } from "@/lib/api";
import type { Theme } from "@/lib/types";

export default function ThemesPage() {
  const [themes, setThemes] = useState<Theme[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      setThemes(await getThemes());
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to load themes");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleDelete(id: number) {
    if (!confirm("Delete this theme?")) return;
    try {
      await deleteTheme(id);
      setThemes((prev) => prev.filter((t) => t.id !== id));
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Delete failed");
    }
  }

  return (
    <div className="p-8 max-w-5xl">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Themes</h1>
          <p className="text-sm text-slate-500 mt-1">
            Manage monitoring themes for news collection
          </p>
        </div>
        <Link
          href="/themes/new"
          className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700 transition-colors"
        >
          + New Theme
        </Link>
      </div>

      {loading && (
        <div className="text-sm text-slate-500 py-12 text-center">
          Loading...
        </div>
      )}

      {error && (
        <div className="rounded-lg bg-red-50 border border-red-200 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      {!loading && !error && themes.length === 0 && (
        <div className="text-center py-16 text-slate-400">
          <p className="text-lg font-medium">No themes yet</p>
          <p className="mt-1 text-sm">
            Create your first theme to start monitoring news.
          </p>
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {themes.map((theme) => (
          <div
            key={theme.id}
            className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm hover:shadow-md transition-shadow"
          >
            <Link href={`/themes/${theme.id}`} className="block">
              <h2 className="text-lg font-semibold text-slate-900 truncate">
                {theme.name}
              </h2>
              {theme.description && (
                <p className="mt-1 text-sm text-slate-500 line-clamp-2">
                  {theme.description}
                </p>
              )}
              <p className="mt-3 text-xs text-slate-400">
                Created {new Date(theme.created_at).toLocaleDateString()}
              </p>
            </Link>
            <div className="mt-3 pt-3 border-t border-slate-100 flex justify-end">
              <button
                onClick={() => handleDelete(theme.id)}
                className="text-xs text-red-500 hover:text-red-700 font-medium transition-colors"
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
