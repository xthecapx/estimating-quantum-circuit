import { PUBLICATION } from "../data/publication";
import type { PaperMetadata } from "../data/types";

export type CitationFormat = "bibtex" | "apa" | "ieee" | "plain";

export function buildCitation(paper: PaperMetadata, format: CitationFormat): string {
  const title = paper.title;
  const year = PUBLICATION.year;
  const isPublished = PUBLICATION.status === "published" && Boolean(PUBLICATION.journalUrl);
  const primaryUrl = isPublished && PUBLICATION.journalUrl ? PUBLICATION.journalUrl : PUBLICATION.githubPdfUrl;

  if (format === "bibtex") {
    if (isPublished) {
      return [
        `@article{sierrasosa${year}scalability,`,
        `  author  = {Sierra-Sosa, Daniel and Lalinde-Pulido, Juan G. and Garc{\\'e}s, Kelly and Marquez, Cristian},`,
        `  title   = {${title}},`,
        `  journal = {${PUBLICATION.targetJournal}},`,
        `  year    = {${year}},`,
        PUBLICATION.journalDoi ? `  doi     = {${PUBLICATION.journalDoi}},` : null,
        `  url     = {${primaryUrl}}`,
        `}`,
      ]
        .filter(Boolean)
        .join("\n");
    }
    return [
      `@unpublished{sierrasosa${year}scalability,`,
      `  author = {Sierra-Sosa, Daniel and Lalinde-Pulido, Juan G. and Garc{\\'e}s, Kelly and Marquez, Cristian},`,
      `  title  = {${title}},`,
      `  year   = {${year}},`,
      `  note   = {Manuscript submitted to ${PUBLICATION.targetJournal}. PDF available on GitHub; dataset archived on Zenodo (${PUBLICATION.zenodoUrl})},`,
      `  url    = {${primaryUrl}}`,
      `}`,
    ].join("\n");
  }

  if (format === "apa") {
    if (isPublished) {
      return `Sierra-Sosa, D., Lalinde-Pulido, J. G., Garcés, K., & Marquez, C. (${year}). ${title}. ${PUBLICATION.targetJournal}. ${primaryUrl}`;
    }
    return `Sierra-Sosa, D., Lalinde-Pulido, J. G., Garcés, K., & Marquez, C. (${year}). ${title} [Manuscript submitted for publication]. GitHub. ${primaryUrl}`;
  }

  if (format === "ieee") {
    if (isPublished) {
      return `D. Sierra-Sosa, J. G. Lalinde-Pulido, K. Garcés, and C. Marquez, "${title}," ${PUBLICATION.targetJournal}, ${year}. [Online]. Available: ${primaryUrl}`;
    }
    return `D. Sierra-Sosa, J. G. Lalinde-Pulido, K. Garcés, and C. Marquez, "${title}," manuscript submitted to ${PUBLICATION.targetJournal}, ${year}. [Online]. Available: ${primaryUrl}`;
  }

  // Plain text / Markdown friendly
  return `Sierra-Sosa, D., Lalinde-Pulido, J. G., Garcés, K., & Marquez, C. (${year}). "${title}." ${isPublished ? PUBLICATION.targetJournal : `Manuscript submitted to ${PUBLICATION.targetJournal}`}. PDF: ${primaryUrl}`;
}
