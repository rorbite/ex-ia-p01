"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import {
  associateChannel,
  collectNews,
  disassociateChannel,
  getChannels,
  getTheme,
  getThemeChannels,
  getThemeNews,
  getThemeSummaries,
  summarizeTheme,
} from "@/lib/api";
import type { Channel, NewsItem, Summary, Theme } from "@/lib/types";

type Tab = "news" | "summaries" | "channels";

export default function ThemeDetailPage() {
  const { id } = useParams<{ id: string }>();
  const themeId = Number(id);

  const [theme, setTheme] = useState<Theme | null>(null);
  const [news, setNews] = useState<NewsItem[]>([]);
  const [summaries, setSummaries] = useState<Summary[]>([]);
  const [themeChannels, setThemeChannels] = useState<Channel[]>([]);
  const [allChannels, setAllChannels] = useState<Channel[]>([]);
  const [tab, setTab] = useState<Tab>("news");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionLoading, setActionLoading] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [t, n, s, tc, ac] = await Promise.all([
        getTheme(themeId),
        getThemeNews(themeId),
        getThemeSummaries(themeId),
        getThemeChannels(themeId),
        getChannels(),
      ]);
      setTheme(t);
      setNews(n);
      setSummaries(s);
      setThemeChannels(tc);
      setAllChannels(ac);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to load theme");
    } finally {
      setLoading(false);
    }
  }, [themeId]);

  useEffect(() => {
    load();
  }, [load]);

  async function handleCollect() {
    setActionLoading("collect");
    try {
      const newItems = await collectNews(themeId);
      setNews((prev) => [...newItems, ...prev]);
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Collection failed");
    } finally {
      setActionLoading(null);
    }
  }

  async function handleSummarize() {
    setActionLoading("summarize");
    try {
      const summary = await summarizeTheme(themeId);
      setSummaries((prev) => [summary, ...prev]);
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Summarization failed");
    } finally {
      setActionLoading(null);
    }
  }

  async function handleAssociate(channelId: number) {
    try {
      await associateChannel(themeId, channelId);
      const ch = allChannels.find((c) => c.id === channelId);
      if (ch) setThemeChannels((prev) => [...prev, ch]);
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Association failed");
    }
  }

  async function handleDisassociate(channelId: number) {
    try {
      await disassociateChannel(themeId, channelId);
      setThemeChannels((prev) => prev.filter((c) => c.id !== channelId));
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Disassociation failed");
    }
  }

  if (loading) {
    return (
      <div className="p-8 text-sm text-slate-500">Loading theme...</div>
    );
  }

  if (error || !theme) {
    return (
      <div className="p-8">
        <div className="rounded-lg bg-red-50 border border-red-200 p-4 text-sm text-red-700">
          {error || "Theme not found"}
        </div>
        <Link
          href="/themes"
          className="inline-block mt-4 text-sm text-blue-600 hover:underline"
        >
          Back to themes
        </Link>
      </div>
    );
  }

  const associatedIds = new Set(themeChannels.map((c) => c.id));
  const availableChannels = allChannels.filter((c) => !associatedIds.has(c.id));

  const tabs: { key: Tab; label: string; count: number }[] = [
    { key: "news", label: "News", count: news.length },
    { key: "summaries", label: "Summaries", count: summaries.length },
    { key: "channels", label: "Channels", count: themeChannels.length },
  ];

  return (
    <div className="p-8 max-w-5xl">
      {/* Header */}
      <div className="mb-6">
        <Link
          href="/themes"
          className="text-sm text-slate-500 hover:text-slate-700 mb-2 inline-block"
        >
          &larr; Back to themes
        </Link>
        <h1 className="text-2xl font-bold text-slate-900">{theme.name}</h1>
        {theme.description && (
          <p className="text-sm text-slate-500 mt-1">{theme.description}</p>
        )}
      </div>

      {/* Actions */}
      <div className="flex gap-3 mb-6">
        <button
          onClick={handleCollect}
          disabled={actionLoading !== null}
          className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {actionLoading === "collect" ? "Collecting..." : "Collect News"}
        </button>
        <button
          onClick={handleSummarize}
          disabled={actionLoading !== null}
          className="rounded-lg bg-purple-600 px-4 py-2 text-sm font-medium text-white hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {actionLoading === "summarize"
            ? "Summarizing..."
            : "Generate Summary"}
        </button>
      </div>

      {/* Tabs */}
      <div className="border-b border-slate-200 mb-6">
        <div className="flex gap-1">
          {tabs.map((t) => (
            <button
              key={t.key}
              onClick={() => setTab(t.key)}
              className={`px-4 py-2.5 text-sm font-medium border-b-2 transition-colors ${
                tab === t.key
                  ? "border-blue-600 text-blue-600"
                  : "border-transparent text-slate-500 hover:text-slate-700"
              }`}
            >
              {t.label}
              <span className="ml-1.5 text-xs text-slate-400">
                ({t.count})
              </span>
            </button>
          ))}
        </div>
      </div>

      {/* Tab content */}
      {tab === "news" && <NewsTab items={news} />}
      {tab === "summaries" && <SummariesTab items={summaries} />}
      {tab === "channels" && (
        <ChannelsTab
          associated={themeChannels}
          available={availableChannels}
          onAssociate={handleAssociate}
          onDisassociate={handleDisassociate}
        />
      )}
    </div>
  );
}

function NewsTab({ items }: { items: NewsItem[] }) {
  if (items.length === 0) {
    return (
      <p className="text-sm text-slate-400 py-8 text-center">
        No news collected yet. Associate channels and click &quot;Collect
        News&quot;.
      </p>
    );
  }

  return (
    <div className="space-y-3">
      {items.map((item) => (
        <div
          key={item.id}
          className="rounded-lg border border-slate-200 bg-white p-4"
        >
          <div className="flex items-start justify-between gap-4">
            <div className="min-w-0">
              <a
                href={item.url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-sm font-medium text-slate-900 hover:text-blue-600 transition-colors line-clamp-2"
              >
                {item.title}
              </a>
              {item.content && (
                <p className="mt-1 text-xs text-slate-500 line-clamp-2">
                  {item.content}
                </p>
              )}
            </div>
          </div>
          <div className="mt-2 flex gap-3 text-xs text-slate-400">
            <span className="font-medium text-slate-500">{item.source}</span>
            {item.published_at && (
              <span>
                {new Date(item.published_at).toLocaleDateString()}
              </span>
            )}
            <span>
              Collected {new Date(item.collected_at).toLocaleString()}
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}

function SummariesTab({ items }: { items: Summary[] }) {
  if (items.length === 0) {
    return (
      <p className="text-sm text-slate-400 py-8 text-center">
        No summaries yet. Collect news first, then click &quot;Generate
        Summary&quot;.
      </p>
    );
  }

  return (
    <div className="space-y-4">
      {items.map((summary) => (
        <div
          key={summary.id}
          className="rounded-lg border border-slate-200 bg-white p-5"
        >
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs text-slate-400">
              {new Date(summary.created_at).toLocaleString()}
            </span>
            <span className="text-xs text-slate-400">
              Based on {summary.news_item_ids.length} news items
            </span>
          </div>
          <p className="text-sm text-slate-700 whitespace-pre-wrap leading-relaxed">
            {summary.text}
          </p>
        </div>
      ))}
    </div>
  );
}

function ChannelsTab({
  associated,
  available,
  onAssociate,
  onDisassociate,
}: {
  associated: Channel[];
  available: Channel[];
  onAssociate: (channelId: number) => void;
  onDisassociate: (channelId: number) => void;
}) {
  return (
    <div className="space-y-6">
      {/* Associated channels */}
      <div>
        <h3 className="text-sm font-semibold text-slate-700 mb-3">
          Associated Channels
        </h3>
        {associated.length === 0 ? (
          <p className="text-sm text-slate-400">
            No channels associated. Add channels below to enable news
            collection.
          </p>
        ) : (
          <div className="space-y-2">
            {associated.map((ch) => (
              <div
                key={ch.id}
                className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-4 py-3"
              >
                <div>
                  <span className="text-sm font-medium text-slate-900">
                    {ch.name}
                  </span>
                  <span className="ml-2 text-xs text-slate-400">
                    {ch.channel_type}
                  </span>
                  {!ch.active && (
                    <span className="ml-2 text-xs text-amber-600 bg-amber-50 px-1.5 py-0.5 rounded">
                      inactive
                    </span>
                  )}
                </div>
                <button
                  onClick={() => onDisassociate(ch.id)}
                  className="text-xs text-red-500 hover:text-red-700 font-medium"
                >
                  Remove
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Available channels */}
      {available.length > 0 && (
        <div>
          <h3 className="text-sm font-semibold text-slate-700 mb-3">
            Available Channels
          </h3>
          <div className="space-y-2">
            {available.map((ch) => (
              <div
                key={ch.id}
                className="flex items-center justify-between rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-3"
              >
                <div>
                  <span className="text-sm font-medium text-slate-700">
                    {ch.name}
                  </span>
                  <span className="ml-2 text-xs text-slate-400">
                    {ch.channel_type}
                  </span>
                </div>
                <button
                  onClick={() => onAssociate(ch.id)}
                  className="text-xs text-blue-600 hover:text-blue-800 font-medium"
                >
                  + Add
                </button>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
