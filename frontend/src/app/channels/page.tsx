"use client";

import { useEffect, useState } from "react";
import {
  createChannel,
  getChannels,
  seedChannels,
  updateChannel,
} from "@/lib/api";
import type { Channel } from "@/lib/types";

export default function ChannelsPage() {
  const [channels, setChannels] = useState<Channel[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      setChannels(await getChannels());
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to load channels");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleSeed() {
    try {
      const seeded = await seedChannels();
      setChannels(seeded);
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Seed failed");
    }
  }

  async function handleToggleActive(channel: Channel) {
    try {
      const updated = await updateChannel(channel.id, {
        active: !channel.active,
      });
      setChannels((prev) =>
        prev.map((c) => (c.id === updated.id ? updated : c))
      );
    } catch (e: unknown) {
      alert(e instanceof Error ? e.message : "Update failed");
    }
  }

  return (
    <div className="p-8 max-w-4xl">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Channels</h1>
          <p className="text-sm text-slate-500 mt-1">
            Manage news collection channels (Google, Facebook, Twitter, etc.)
          </p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={handleSeed}
            className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 transition-colors"
          >
            Seed Defaults
          </button>
          <button
            onClick={() => setShowForm(!showForm)}
            className="rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700 transition-colors"
          >
            + New Channel
          </button>
        </div>
      </div>

      {showForm && (
        <NewChannelForm
          onCreated={(ch) => {
            setChannels((prev) => [...prev, ch]);
            setShowForm(false);
          }}
          onCancel={() => setShowForm(false)}
        />
      )}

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

      {!loading && !error && channels.length === 0 && (
        <div className="text-center py-16 text-slate-400">
          <p className="text-lg font-medium">No channels yet</p>
          <p className="mt-1 text-sm">
            Click &quot;Seed Defaults&quot; to create Google, Facebook, and
            Twitter channels.
          </p>
        </div>
      )}

      <div className="space-y-3">
        {channels.map((channel) => (
          <div
            key={channel.id}
            className="flex items-center justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
          >
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-base font-semibold text-slate-900">
                  {channel.name}
                </h2>
                <span className="text-xs text-slate-400 bg-slate-100 px-2 py-0.5 rounded-full">
                  {channel.channel_type}
                </span>
                <span
                  className={`text-xs px-2 py-0.5 rounded-full ${
                    channel.active
                      ? "text-emerald-700 bg-emerald-50"
                      : "text-amber-700 bg-amber-50"
                  }`}
                >
                  {channel.active ? "active" : "inactive"}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1">
                Created {new Date(channel.created_at).toLocaleDateString()}
              </p>
            </div>
            <button
              onClick={() => handleToggleActive(channel)}
              className={`text-xs font-medium px-3 py-1.5 rounded-lg transition-colors ${
                channel.active
                  ? "text-amber-600 border border-amber-200 hover:bg-amber-50"
                  : "text-emerald-600 border border-emerald-200 hover:bg-emerald-50"
              }`}
            >
              {channel.active ? "Deactivate" : "Activate"}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}

function NewChannelForm({
  onCreated,
  onCancel,
}: {
  onCreated: (channel: Channel) => void;
  onCancel: () => void;
}) {
  const [name, setName] = useState("");
  const [channelType, setChannelType] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim() || !channelType.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const channel = await createChannel({
        name: name.trim(),
        channel_type: channelType.trim(),
      });
      onCreated(channel);
    } catch (err: unknown) {
      setError(
        err instanceof Error ? err.message : "Failed to create channel"
      );
      setSubmitting(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="mb-6 rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4"
    >
      {error && (
        <div className="rounded-lg bg-red-50 border border-red-200 p-3 text-sm text-red-700">
          {error}
        </div>
      )}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label
            htmlFor="ch-name"
            className="block text-sm font-medium text-slate-700 mb-1"
          >
            Name
          </label>
          <input
            id="ch-name"
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g. Reuters"
            required
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>
        <div>
          <label
            htmlFor="ch-type"
            className="block text-sm font-medium text-slate-700 mb-1"
          >
            Type
          </label>
          <input
            id="ch-type"
            type="text"
            value={channelType}
            onChange={(e) => setChannelType(e.target.value)}
            placeholder="e.g. rss, google, twitter"
            required
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>
      </div>
      <div className="flex gap-3">
        <button
          type="submit"
          disabled={submitting}
          className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50 transition-colors"
        >
          {submitting ? "Creating..." : "Create Channel"}
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 transition-colors"
        >
          Cancel
        </button>
      </div>
    </form>
  );
}
