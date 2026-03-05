export type AgeGroup = "15-25" | "26-35" | "36-45" | "46-55";
export type Gender = "Male" | "Female" | "Unknown";
export type Emotion = "Happy" | "Angry" | "Sad" | "Surprise" | "Disgust" | "Fear" | "Neutral";
export type Region = "North India" | "South India" | "East India" | "West India" | "Other";
export type Language = "Hindi" | "English";
export type VideoMethod = "Scraped" | "Manual";

export type VideoRecord = {
  video_id: string;
  video_method: VideoMethod;
  language: Language;
  gender: Gender;
  age_group: AgeGroup;
  region: Region;
  emotion: Emotion;
  description: string;
  source_url?: string;
  file_path?: string;
  created_at?: string;
};

export type VideoFilters = Partial<{
  language: Language;
  age_group: AgeGroup;
  gender: Gender;
  emotion: Emotion;
  region: Region;
}>;

export type ScrapeRequest = VideoFilters & {
  keywords: string[];
  max_results: number;
};
