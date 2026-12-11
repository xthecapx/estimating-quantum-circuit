/**
 * Centralized publication & manuscript links.
 *
 * When the paper is accepted and published in npj Quantum Information:
 *   1. Change `status` to "published"
 *   2. Fill in `journalUrl` and `journalDoi`
 * The hero, topbar, and provenance footer will automatically display the live journal link.
 */
export const PUBLICATION = {
  targetJournal: "npj Quantum Information",
  status: "submitted" as "submitted" | "published",
  journalUrl: null as string | null,
  journalDoi: null as string | null,
  zenodoDoi: "10.5281/zenodo.24486377",
  zenodoUrl: "https://doi.org/10.5281/zenodo.24486377",
  pdfPath: "./paper/quantum-security-ground-truth.pdf",
  githubPdfUrl:
    "https://github.com/xthecapx/estimating-quantum-circuit/blob/main/papers/quantum-security-ground-truth/main.pdf",
  repoUrl: "https://github.com/xthecapx/estimating-quantum-circuit/tree/main/papers/quantum-security-ground-truth",
  year: 2026,
  dashboardUrl: "../dashboard/",
  siteHomeUrl: "../",
};
