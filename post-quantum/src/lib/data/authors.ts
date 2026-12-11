import type { LocalizedText } from "./types";

export interface ResearcherProfile {
  id: string;
  name: string;
  corresponding: boolean;
  department: LocalizedText;
  institution: string;
  location: string;
  email: string;
  orcid: string;
  orcidUrl: string;
  /**
   * Optional direct LinkedIn profile URL (e.g. "https://www.linkedin.com/in/...").
   * When null, the UI links to a pre-filled LinkedIn people search for the researcher.
   */
  linkedinUrl: string | null;
  contribution: LocalizedText;
}

export const RESEARCHERS: ResearcherProfile[] = [
  {
    id: "sierra-sosa",
    name: "Daniel Sierra-Sosa",
    corresponding: true,
    department: {
      en: "Department of Computer Science",
      es: "Departamento de Ciencias de la Computación",
    },
    institution: "The Catholic University of America",
    location: "Washington, DC, USA",
    email: "sierrasosa@cua.edu",
    orcid: "0000-0003-1326-0867",
    orcidUrl: "https://orcid.org/0000-0003-1326-0867",
    linkedinUrl: null,
    contribution: {
      en: "Corresponding author · Quantum computing perspective, analysis review, and manuscript editing.",
      es: "Autor de correspondencia · Perspectiva de computación cuántica, revisión y edición del manuscrito.",
    },
  },
  {
    id: "lalinde-pulido",
    name: "Juan G. Lalinde-Pulido",
    corresponding: false,
    department: {
      en: "Area of Fundamental Sciences",
      es: "Área de Ciencias Fundamentales",
    },
    institution: "Universidad EAFIT",
    location: "Medellín, Colombia",
    email: "jlalinde@eafit.edu.co",
    orcid: "0000-0001-6002-9647",
    orcidUrl: "https://orcid.org/0000-0001-6002-9647",
    linkedinUrl: null,
    contribution: {
      en: "Cryptographic threat synthesis, post-quantum standards alignment, and manuscript review.",
      es: "Síntesis criptográfica, alineación con estándares post-cuánticos y revisión del manuscrito.",
    },
  },
  {
    id: "garces",
    name: "Kelly Garcés",
    corresponding: false,
    department: {
      en: "Department of Systems and Computing Engineering",
      es: "Departamento de Ingeniería de Sistemas y Computación",
    },
    institution: "Universidad de los Andes",
    location: "Bogotá, Colombia",
    email: "kj.garces971@uniandes.edu.co",
    orcid: "0000-0002-1070-439X",
    orcidUrl: "https://orcid.org/0000-0002-1070-439X",
    linkedinUrl: null,
    contribution: {
      en: "Software engineering & computer science perspective, architectural framing, and manuscript review.",
      es: "Perspectiva de ingeniería de software y computación, enfoque arquitectónico y revisión.",
    },
  },
  {
    id: "marquez",
    name: "Cristian Marquez",
    corresponding: false,
    department: {
      en: "Department of Systems and Computing Engineering",
      es: "Departamento de Ingeniería de Sistemas y Computación",
    },
    institution: "Universidad de los Andes",
    location: "Bogotá, Colombia",
    email: "c.marquezb@uniandes.edu.co",
    orcid: "0009-0003-2708-0469",
    orcidUrl: "https://orcid.org/0009-0003-2708-0469",
    linkedinUrl: null,
    contribution: {
      en: "Study conception, multi-provider cloud QPU campaigns, reproduction pipeline, and manuscript drafting.",
      es: "Concepción del estudio, campañas QPU en la nube, pipeline de reproducción y redacción.",
    },
  },
];

export function researcherLinkedinHref(r: ResearcherProfile): string {
  if (r.linkedinUrl) return r.linkedinUrl;
  const q = encodeURIComponent(`${r.name} ${r.institution}`);
  return `https://www.linkedin.com/search/results/people/?keywords=${q}`;
}
