import type { Lang, LocalizedText } from "../data/types";
import { en, type Dictionary } from "./en";
import { es } from "./es";

export const dictionaries: Record<Lang, Dictionary> = { en, es };

export function dict(lang: Lang): Dictionary {
  return dictionaries[lang];
}

export function pick(text: LocalizedText, lang: Lang): string {
  return text[lang];
}
