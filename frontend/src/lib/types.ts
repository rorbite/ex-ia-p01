export interface Theme {
  id: number;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface Channel {
  id: number;
  name: string;
  channel_type: string;
  config: Record<string, unknown> | null;
  active: boolean;
  created_at: string;
  updated_at: string;
}

export interface NewsItem {
  id: number;
  title: string;
  url: string;
  source: string;
  published_at: string | null;
  content: string | null;
  raw_data: Record<string, unknown> | null;
  collected_at: string;
  theme_id: number;
  channel_id: number | null;
}

export interface Summary {
  id: number;
  text: string;
  created_at: string;
  theme_id: number;
  news_item_ids: number[];
}
