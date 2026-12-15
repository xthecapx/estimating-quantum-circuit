<script lang="ts">
  import type { Lang, PaperData } from "../lib/data/types";
  import { PUBLICATION } from "../lib/data/publication";
  import { dict } from "../lib/i18n";

  let { data, lang }: { data: PaperData; lang: Lang } = $props();
  const t = $derived(dict(lang).ch6);
  const es = $derived(lang === "es");
  const shots = $derived(data.runtimeCohorts.reduce((sum, group) => sum + group.totalShots, 0));

  const hardwareCohorts = $derived([
    { backend: "IBM Fez (Heron r2, 156q)", window: es ? "29 oct – 23 nov" : "Oct 29 – Nov 23", configs: 215, jobs: data.provenance.jobs_by_backend["ibm_fez"], shots: 1024 },
    { backend: "IBM Kingston (Heron r2, 156q)", window: es ? "10 nov – 6 dic" : "Nov 10 – Dec 6", configs: 211, jobs: data.provenance.jobs_by_backend["ibm_kingston"], shots: 1024 },
    { backend: "IBM Marrakesh (Heron r2, 156q)", window: es ? "16 nov" : "Nov 16", configs: 42, jobs: data.provenance.jobs_by_backend["ibm_marrakesh"], shots: 1024 },
    { backend: "Rigetti Cepheus-1-108Q (108q)", window: es ? "25 nov – 1 dic" : "Nov 25 – Dec 1", configs: 82, jobs: data.provenance.jobs_by_backend["Cepheus-1-108Q"], shots: 1024 },
    { backend: "IonQ Forte-1 (36q)", window: es ? "25 nov" : "Nov 25", configs: 10, jobs: data.provenance.jobs_by_backend["Forte-1"], shots: 100 },
  ]);

  const softwareRows = $derived([
    { pkg: "Qiskit", ibm: "2.4.1, 2.6.2", braket: "2.6.2" },
    { pkg: "Qiskit IBM Runtime", ibm: "0.47.0, 0.51.0, 0.52.0", braket: "—" },
    { pkg: "qiskit-braket-provider / Braket SDK", ibm: "—", braket: "0.23.2 / 1.126.1" },
    { pkg: "qWard", ibm: "0.28.2, 0.29.1, 0.30.0", braket: "0.30.0" },
    { pkg: es ? "Optimización / Semilla de compilación" : "Optimization level / Transpiler seed", ibm: "3 / 11", braket: "3 / 11" },
  ]);
</script>

<details class="lab-details">
  <summary>{t.dataTitle}</summary>
  <p>{es
    ? `Cada trabajo agrupa varias ejecuciones del mismo circuito. Entre el 29 de octubre y el 6 de diciembre de 2026 se registraron ${shots.toLocaleString(lang)} mediciones. Cada configuración tuvo el mismo peso al resumir los resultados de un procesador y una familia de circuitos.`
    : `Each job repeats a circuit many times. From October 29 to December 6, 2026, the study recorded ${shots.toLocaleString(lang)} measurements. When summarizing a circuit family on a processor, each configuration received equal weight.`}</p>
  <p>{es ? "IBM y Rigetti registraron 1024 mediciones por trabajo. Las pruebas exploratorias de IonQ usaron 100." :
    "IBM and Rigetti recorded 1,024 measurements per job. The exploratory IonQ runs used 100."}</p>
  <div class="btn-row">
    <a href={PUBLICATION.zenodoUrl} target="_blank" rel="noreferrer">{es ? "Datos en Zenodo" : "Data on Zenodo"} ↗</a>
    <a href="./data/paper-data.json" download>{es ? "Datos de esta guía" : "Guide data"} · JSON ↓</a>
    <a href="{PUBLICATION.pdfPath}#page=17" target="_blank" rel="noreferrer">{es ? "Métodos" : "Methods"} · PDF ↗</a>
  </div>
  <details class="prov-body">
    <summary>{es ? "Procesadores y software · Tablas 7 y 8" : "Processors and software · Tables 7–8"}</summary>
    <h4>{t.cohortHeading}</h4>
    <div class="table-scroll" style="margin-bottom: 16px;">
      <table class="data-table">
        <thead>
          <tr>
            <th>{es ? "Procesador" : "Processor"}</th>
            <th>{es ? "Fechas" : "Dates"} (2026)</th>
            <th>{es ? "Configs." : "Configs"}</th>
            <th>{es ? "Trabajos" : "Jobs"}</th>
            <th>{es ? "Mediciones por trabajo" : "Shots per job"}</th>
          </tr>
        </thead>
        <tbody>
          {#each hardwareCohorts as row}
            <tr>
              <td>{row.backend}</td>
              <td data-label={es ? "Fechas" : "Dates"}>{row.window}</td>
              <td class="mono" data-label={es ? "Configuraciones" : "Configurations"}>{row.configs}</td>
              <td class="mono" data-label={es ? "Trabajos" : "Jobs"}>{row.jobs.toLocaleString(lang)}</td>
              <td class="mono" data-label={es ? "Mediciones por trabajo" : "Shots per job"}>{row.shots.toLocaleString(lang)}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>

    <h4>{t.softwareHeading}</h4>
    <div class="table-scroll" style="margin-bottom: 16px;">
      <table class="data-table">
        <thead>
          <tr>
            <th>{es ? "Paquete / ajuste" : "Package / Setting"}</th>
            <th>{es ? "Registros IBM" : "IBM Records"}</th>
            <th>{es ? "Registros Braket" : "Braket Records"}</th>
          </tr>
        </thead>
        <tbody>
          {#each softwareRows as row}
            <tr>
              <td>{row.pkg}</td>
              <td class="mono" data-label="IBM">{row.ibm}</td>
              <td class="mono" data-label="Braket">{row.braket}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>

    <p>{es ? "El entorno de reproducción registró qWard 1.0.0. Para calcular los intervalos se repitió el muestreo" : "The reproduction environment recorded qWard 1.0.0. To calculate intervals, the researchers resampled the data"}
      {data.provenance.bootstrap.draws.toLocaleString(lang)} {es ? "veces con la semilla" : "times using seed"} {data.provenance.bootstrap.seed}.</p>
  </details>
  <details class="hashes">
    <summary>{t.shaHeading} · SHA-256</summary>
    <p>{es ? "Compara el código de cada archivo con el que calcules en tu copia para verificar que coincidan." : "Compare each file’s fingerprint with the one computed from your copy to verify that the files match."}</p>
    <div class="sha-list mono">
    {#each Object.entries(data.provenance.input_sha256) as [file, hash]}
      <div class="sha-row">
        <span class="sha-file">{file}</span>
        <span class="sha-hash">{hash}</span>
      </div>
    {/each}
    </div>
  </details>
</details>

<style>
  .btn-row { gap:8px 18px; font-size:.85rem; margin:12px 0; }
  .table-scroll { overflow-wrap:normal; }
  @media(max-width:740px) {
    .data-table, tbody, tr { display:block; }
    thead { position:absolute; clip-path:inset(50%); width:1px; height:1px; overflow:hidden; }
    table.data-table td { display:block; font-size:.8rem; overflow-wrap:anywhere; padding:5px 9px; border:0; }
    table.data-table td:first-child { background:var(--surface-tint); font-weight:700; }
    td[data-label]::before { content:attr(data-label) " · "; color:var(--muted); font-family:system-ui,sans-serif; }
  }
  .sha-row > span { min-width:0; overflow-wrap:anywhere; }
  .prov-body {
    margin-top: 16px;
  }

  .prov-body h4 {
    margin: 0 0 8px;
    font-size: 0.95rem;
  }

  .sha-list {
    max-height: 240px;
    overflow-y: auto;
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    background: var(--paper);
    padding: 10px 12px;
    font-size: 0.73rem;
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  .sha-row {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    border-bottom: 1px solid var(--line);
    padding-bottom: 4px;
  }

  .sha-row:last-child {
    border-bottom: 0;
    padding-bottom: 0;
  }

  .sha-file {
    font-weight: 700;
    color: var(--ink);
  }

  .sha-hash {
    color: var(--muted);
    word-break: break-all;
  }

</style>
