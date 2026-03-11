import type { Channel, NewsItem, Summary, Theme } from "./types";

const API_BASE = "/api";

async function fetchAPI<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || res.statusText);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

// --- Themes ---

export function getThemes(): Promise<Theme[]> {
  return fetchAPI("/themes");
}

export function getTheme(id: number): Promise<Theme> {
  return fetchAPI(`/themes/${id}`);
}

export function createTheme(data: {
  name: string;
  description?: string;
}): Promise<Theme> {
  return fetchAPI("/themes", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function deleteTheme(id: number): Promise<void> {
  return fetchAPI(`/themes/${id}`, { method: "DELETE" });
}

// --- Theme <-> Channel associations ---

export function getThemeChannels(themeId: number): Promise<Channel[]> {
  return fetchAPI(`/themes/${themeId}/channels`);
}

export function associateChannel(
  themeId: number,
  channelId: number
): Promise<void> {
  return fetchAPI(`/themes/${themeId}/channels/${channelId}`, {
    method: "POST",
  });
}

export function disassociateChannel(
  themeId: number,
  channelId: number
): Promise<void> {
  return fetchAPI(`/themes/${themeId}/channels/${channelId}`, {
    method: "DELETE",
  });
}

// --- News collection ---

export function collectNews(themeId: number): Promise<NewsItem[]> {
  return fetchAPI(`/themes/${themeId}/collect`, { method: "POST" });
}

export function getThemeNews(themeId: number): Promise<NewsItem[]> {
  return fetchAPI(`/themes/${themeId}/news`);
}

// --- Summaries ---

export function summarizeTheme(themeId: number): Promise<Summary> {
  return fetchAPI(`/themes/${themeId}/summarize`, { method: "POST" });
}

export function getThemeSummaries(themeId: number): Promise<Summary[]> {
  return fetchAPI(`/themes/${themeId}/summaries`);
}

// --- Channels ---

export function getChannels(): Promise<Channel[]> {
  return fetchAPI("/channels");
}

export function createChannel(data: {
  name: string;
  channel_type: string;
  config?: Record<string, unknown>;
  active?: boolean;
}): Promise<Channel> {
  return fetchAPI("/channels", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function updateChannel(
  id: number,
  data: Partial<{
    name: string;
    channel_type: string;
    config: Record<string, unknown>;
    active: boolean;
  }>
): Promise<Channel> {
  return fetchAPI(`/channels/${id}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export function seedChannels(): Promise<Channel[]> {
  return fetchAPI("/channels/seed", { method: "POST" });
}
