import type { Dictionary } from "./en";

export const es: Dictionary = {
  nav: {
    brandTag: "EDICIÓN INTERACTIVA DEL ARTÍCULO",
    spineAria: "Navegación por capítulos tipo libro",
    youAreHere: "Leyendo",
    chapters: [
      { id: "ch0", num: "00", short: "Inicio", title: "Estado real vs. hype", paperRef: "Resumen e Intro." },
      { id: "ch1", num: "01", short: "App", title: "Dónde es vulnerable tu sistema", paperRef: "Resultados §1 · Fig. 1, T1" },
      { id: "ch2", num: "02", short: "Ruido", title: "Por qué los chips pierden señal", paperRef: "Resultados §2 · Fig. 2, T2" },
      { id: "ch3", num: "03", short: "N=15", title: "El orden para N = 15", paperRef: "Resultados §3 · Fig. 3, T3" },
      { id: "ch4", num: "04", short: "Escala", title: "Esperas en la nube y escala real", paperRef: "Resultados §4 y Disc. · T4–T6" },
      { id: "ch5", num: "05", short: "Plan", title: "¿Cuándo debe actuar un equipo?", paperRef: "Intro. y Disc. · Riesgo temporal" },
      { id: "ch6", num: "06", short: "Datos", title: "Límites, fórmulas y datos abiertos", paperRef: "Disc. y Métodos · T7–T8" },
    ],
    paperBadgePrefix: "En el artículo:",
    openPdf: "Abrir PDF",
    downloadPdf: "Descargar PDF",
    citeUs: "Citar este estudio",
    zenodo: "Dataset en Zenodo",
    readJournal: "Leer en",
    targetJournal: "Revista objetivo:",
    thesisDashboard: "Dashboard QAQS (Tesis)",
    langSwitchAria: "Cambiar idioma a inglés",
    mobileIndex: "Capítulos",
  },
  hero: {
    kicker: "Monografía interactiva · 2,919 ejecuciones reales en QPU · Finales de 2026",
    headlineHook: "¿Qué pueden hacer los procesadores cuánticos actuales?",
    subtitle:
      "Sigue una solicitud en la nube. Explora 2,919 ejecuciones en IBM, Rigetti e IonQ. Después, prueba un plan de migración en distintos escenarios.",
    sourceNote:
      "Los resultados de hardware provienen del estudio. La aplicación y los escenarios de migración son ilustrativos.",
    mapHeading: "Cómo conecta esta guía interactiva con el artículo",
    mapLead:
      "Elige una pregunta o recorre los capítulos en orden.",
    mapCards: [
      {
        id: "ch1",
        num: "01",
        title: "¿Dónde usa criptografía una aplicación?",
        whatYouDo:
          "Sigue una solicitud del navegador al respaldo.",
        paperRef: "Artículo § Resultados 1 · Mapa del sistema (Fig. 1 y Tabla 1)",
      },
      {
        id: "ch2",
        num: "02",
        title: "¿Por qué se pierde señal?",
        whatYouDo:
          "Compara tres circuitos y descuenta el azar.",
        paperRef: "Artículo § Resultados 2 · Pruebas en hardware (Fig. 2 y Tabla 2)",
      },
      {
        id: "ch3",
        num: "03",
        title: "¿Puede Shor superar al azar?",
        whatYouDo:
          "Cambia el circuito y compara los resultados.",
        paperRef: "Artículo § Resultados 3 · Factorizar 15 (Fig. 3 y Tabla 3)",
      },
      {
        id: "ch4",
        num: "04",
        title: "¿Qué muestran los experimentos más grandes?",
        whatYouDo:
          "Examina tiempos en la nube y nueve estudios.",
        paperRef: "Artículo § Resultados 4 y Discusión · Tiempos y escala (Tablas 4–6)",
      },
      {
        id: "ch5",
        num: "05",
        title: "¿Cuándo conviene migrar?",
        whatYouDo:
          "Prueba plazos y exporta un resumen.",
        paperRef: "Artículo § Intro. y Discusión · Riesgo temporal y estándares",
      },
      {
        id: "ch6",
        num: "06",
        title: "¿Cómo puedo verificar la evidencia?",
        whatYouDo:
          "Revisa cálculos, métodos y fuentes.",
        paperRef: "Artículo § Limitaciones y Métodos · Apéndice (Tablas 7–8)",
      },
    ],
    stats: [
      { value: "2,919", label: "Trabajos QPU completados" },
      { value: "5 / 3", label: "Procesadores / proveedores" },
      { value: "4,582 s", label: "Uso QPU registrado en IBM (RU)" },
      { value: "0", label: "Predicciones de fecha Día Q" },
    ],
    trapsHeading: "Dos errores opuestos al evaluar el riesgo cuántico",
    trapsLead:
      "Desliza el control hacia la izquierda o la derecha para comparar ambos extremos con lo que realmente muestran las mediciones.",
    trapsSliderHint: "Desliza o elige una opción",
    traps: [
      {
        id: "panic",
        label: "Trampa 1: Pánico",
        claim: "«Ya existen chips de 156 cúbits: ¡el cifrado de internet caerá mañana!»",
        visualBadge: "Medido en un chip IBM de 156 cúbits",
        metric: "9.0%",
        metricLabel: "Tasa de éxito en una prueba base de 10 cúbits—muy lejos de los ~20,000 a 1 millón de cúbits para romper el cifrado actual",
        takeaway:
          "El número de cúbits en los titulares oculta el ruido del hardware. En los chips reales en la nube hoy, pruebas pequeñas de factorización caen cerca del azar puro mucho antes de alcanzar claves reales.",
      },
      {
        id: "balanced",
        label: "Equilibrio con evidencia",
        claim: "«Mide los chips actuales con rigor y actualiza según cuánto tiempo deban seguir secretos tus datos.»",
        visualBadge: "Enfoque de este estudio",
        metric: "Secreto + Cambio",
        metricLabel: "La prioridad depende de cuánto tiempo deben seguir privados los datos más los años que toma migrar—no de adivinar fechas",
        takeaway:
          "Los chips ruidosos de hoy aún no rompen el cifrado actual, pero esperar a que existan máquinas corregidas ya llega tarde para secretos de 15 años y migraciones empresariales lentas.",
      },
      {
        id: "complacency",
        label: "Trampa 2: Exceso de calma",
        claim: "«Los chips actuales fallan en 10 cúbits: podemos ignorar esto por 20 años.»",
        visualBadge: "Exposición silenciosa a futuro",
        metric: "Grabar hoy",
        metricLabel: "El tráfico cifrado y respaldos de largo plazo copiados hoy pueden guardarse y abrirse años después",
        takeaway:
          "Actualizar el cifrado después de que alguien intercepte información sensible no protege el tráfico pasado, y renovar sistemas y dispositivos a gran escala toma años.",
      },
    ],
    mythsHeading: "Pon a prueba tu intuición: 4 afirmaciones frecuentes",
    mythsLead: "Elige un veredicto en cada titular para girar la tarjeta y ver la medición real o el mecanismo criptográfico.",
    verdictButtons: {
      true: "Correcto",
      misleading: "Engañoso",
      missing: "Falta contexto",
    },
    testedCounter: "afirmaciones evaluadas",
    myths: [
      {
        id: "myth-qubits",
        headline: "«Un chip en la nube de 156 cúbits puede ejecutar ataques de 156 cúbits.»",
        expected: "misleading",
        verdictLabel: "Engañoso — cúbits físicos ≠ cúbits lógicos corregidos",
        evidence:
          "En nuestros 2,919 trabajos sobre chips IBM Heron r2 de 156q, QFT ida y vuelta cayó de 95.5% (2q) a 9.0% (10q), y Grover de 5 cúbits bajó a 6.9%–19.3% crudo con 517 compuertas 2Q medianas.",
        miniBar: [
          { label: "QFT 2q", value: 95.5, display: "95.5%" },
          { label: "QFT 6q", value: 52.8, display: "52.8%" },
          { label: "QFT 10q", value: 9.0, display: "9.0%" },
        ],
      },
      {
        id: "myth-shor15",
        headline: "«El hardware de IBM ya factorizó 15: Shor general ya funciona.»",
        expected: "missing",
        verdictLabel: "Falta contexto — depende de atajos por base y configuración",
        evidence:
          "La base a=4 (orden 2, 59–115 compuertas 2Q) retuvo 7.1%–39.5% de señal normalizada, mientras las bases de orden 4 (a=2 y a=7) quedaron junto al 0% de azar (−3.6% a +4.4%) bajo el protocolo original.",
        miniBar: [
          { label: "a=4 (orden 2)", value: 37.4, display: "+37.4%" },
          { label: "a=2 (orden 4)", value: 4.4, display: "+4.4%" },
          { label: "a=7 (orden 4)", value: 0.3, display: "+0.3%" },
        ],
      },
      {
        id: "myth-grover",
        headline: "«Grover rompe AES-256 igual que Shor rompe RSA.»",
        expected: "misleading",
        verdictLabel: "Engañoso — búsqueda cuadrática ≠ factorización polinomial",
        evidence:
          "Shor rompe criptografía de clave pública exponencialmente más rápido; Grover solo ofrece aceleración cuadrática y exige circuitos reversibles seriales enormes para AES/SHA—aunque un archivo AES-256 hereda riesgo de Shor si su clave se envuelve con RSA/ECC.",
        miniBar: [
          { label: "GHZ 20q (corto)", value: 81.8, display: "81.8%" },
          { label: "Grover 5q (Fez)", value: 9.6, display: "9.6%" },
        ],
      },
      {
        id: "myth-wait",
        headline: "«Como los circuitos ruidosos fallan en 10 cúbits, podemos aplazar PQC sin riesgo.»",
        expected: "misleading",
        verdictLabel: "Engañoso — la exposición de Mosca empieza antes del Día Q",
        evidence:
          "Las sesiones TLS grabadas (M1) y archivos con claves RSA (M2, M5) con larga confidencialidad (X) más despliegues PKI/firmware de varios años (Y) exigen actuar pronto bajo X + Y > Z.",
        miniBar: [
          { label: "Secreto X", value: 80, display: "20 años" },
          { label: "Migración Y", value: 20, display: "5 años" },
        ],
      },
    ],
  },
  ch1: {
    eyebrow: "Capítulo 1 · Anatomía del software en producción",
    title: "Sigue una solicitud desde el inicio de sesión hasta el respaldo",
    lead:
      "Pulsa Reproducir o avanza paso a paso. Selecciona un componente para ver su función.",
    stageButtons: {
      stage1: "1. Tráfico normal",
      stage2: "2. Mapa M1–M8",
      stage3: "3. Amenazas cuánticas",
      stage4: "4. Escudos PQC",
    },
    fab: {
      play: "Reproducir",
      pause: "Pausar",
      next: "Siguiente",
      revealMap: "Revelar M1–M8",
      simulateThreats: "Ver amenazas",
      enableShields: "Activar PQC",
      replay: "Repetir",
      prevAria: "Paso anterior",
      finishedBadge: "Simulación completa",
    },
    beats: [
      {
        title: "Abrir una conexión cifrada",
        desc: "Tu dispositivo verifica el certificado del servidor y abre un túnel cifrado.",
      },
      {
        title: "Verificar la sesión",
        desc: "La aplicación comprueba tu contraseña al iniciar sesión y valida el token en cada solicitud.",
      },
      {
        title: "Guardar el registro",
        desc: "La base de datos guarda el registro cifrado. La bóveda protege la clave que lo cifra.",
      },
      {
        title: "Conservar un respaldo",
        desc: "El archivo conserva el registro cifrado y la clave protegida durante 15 años. El software recibe actualizaciones firmadas.",
      },
    ],
    threatModes: {
      none: {
        label: "Tráfico habitual",
        desc: "Elige un componente para ver su función.",
      },
      hndl: {
        label: "Capturar hoy, descifrar después",
        desc: "Un observador podría guardar tráfico cifrado (M1) o copias de claves protegidas (M2 y M5) para analizarlos después.",
      },
      shor: {
        label: "Shor y las claves públicas",
        desc: "Una futura máquina tolerante a fallos podría exponer claves de M1, M2 y M5 y permitir falsificaciones de certificados y firmas en M3 y M4.",
      },
      grover: {
        label: "Grover y las claves simétricas",
        desc: "Grover acelera la búsqueda. La base de datos, las contraseñas y las sesiones (M6–M8) también dependen de la protección de las claves.",
      },
    },
    pqcToggleLabel: "Activar escudos PQC (ML-KEM híbrido + Envoltorio PQC + ML-DSA/SLH-DSA)",
    pqcActiveNote:
      "Compara las conexiones, respaldos y firmas tras la migración. Las copias capturadas antes quedan fuera de esta protección.",
    envelopeZoomTitle: "Cómo se protege un respaldo",
    envelopeZoomLead:
      "Aunque el contenido use AES-256 resistente, envolver la clave AES con RSA/ECC permite a Shor abrir el sobre exterior.",
    envelopeOuterRsa: "Cerradura externa: Envoltorio RSA / ECC (vulnerable a Shor)",
    envelopeOuterPqc: "Cerradura externa: Envoltorio ML-KEM / PQC (Sellado)",
    envelopeInnerAes: "Caja fuerte interna: Carga AES-256 (muro cuadrático ante Grover)",
    envelopeVerdictBroken: "Si falla la protección exterior, la clave queda expuesta aunque AES resista.",
    envelopeVerdictSafe: "La nueva protección se aplica a respaldos futuros. Las copias anteriores conservan su protección original.",
    legend: {
      capture: "Exposición a captura (M1, M2)",
      trust: "Infraestructura de confianza (M3, M4, M5)",
      review: "Revisión de algoritmos y dependencias (M6, M7, M8)",
      runtimePath: "Flechas sólidas: flujo de ejecución y datos",
      trustPath: "Flechas punteadas: dependencias de confianza y ciclo de claves",
    },
    dossier: {
      heading: "Componente",
      everydayLabel: "Función",
      primitivesLabel: "Primitivas típicas",
      threatLabel: "Qué podría cambiar",
      retroLabel: "¿Qué pasa con los datos capturados?",
      priorityLabel: "Prioridad de migración",
      standardLabel: "Estándar NIST / IETF",
      bottleneckLabel: "Realidad de ingeniería",
      tapPrompt: "Haz clic en cualquier componente de la simulación superior para inspeccionar su ficha completa.",
    },
  },
  ch2: {
    eyebrow: "Capítulo 2 · Escalabilidad empírica (2,919 ejecuciones)",
    title: "Por qué un circuito más pequeño puede perder más señal",
    lead:
      "Compara circuitos en IBM Fez y descubre cuánto del éxito se podría explicar por azar.",
    raceTitle: "¿Qué circuito tuvo la mayor tasa de éxito?",
    racePrompt: "Elige un circuito o consulta las mediciones directamente.",
    raceReveal: "Ver resultados",
    raceCorrect: "Elegiste la tasa más alta.",
    raceSurprise: "GHZ obtuvo el 81.8%. Grover usó menos cúbits, pero unas 27 veces más compuertas de dos cúbits.",
    raceLaneMeta: {
      qubits: "cúbits",
      gates: "compuertas 2Q",
      depth: "profundidad",
      success: "éxito medido",
    },
    floorTitle: "¿Cuánto éxito se explica por azar?",
    floorLead:
      "En esta prueba de estimación de fase de tres cúbits se aceptan 3 de 4 resultados. El azar ya da un 75%. Los puntos muestran proporciones redondeadas.",
    floorToggleRaw: "Mostrando éxito crudo (96.0%)",
    floorToggleAdj: "83.9% corregido en el artículo",
    floorBtnPeel: "Descontar el azar",
    floorBtnRestore: "Ver todos los puntos",
    floorLegendChance: "75 aciertos esperados por azar",
    floorLegendGain: "21 aciertos por encima del azar",
    floorLegendMiss: "4 fallos",
    explorerTitle: "Explora las ejecuciones registradas",
    tabs: {
      stack: "Pila de búsqueda de orden · IBM (Fig. 2a)",
      providers: "Entre proveedores · QFT SR (Fig. 2b)",
      cohorts: "Las 34 cohortes backend–algoritmo (Tabla 2)",
    },
    metricRaw: "Éxito crudo (p̂)",
    metricAdj: "Corregido por azar (p̂_adj)",
    showBands: "Mostrar bandas mín–máx observadas",
    ionqCaveat:
      "IonQ Forte-1 ejecutó una prueba QFT de 100 disparos por ancho. La cobertura varía entre proveedores y no permite clasificarlos.",
    cohortFilterAll: "Todos los proveedores",
    cohortTableCols: {
      backend: "Procesador",
      workload: "Algoritmo",
      width: "Ancho (q)",
      twoQ: "Compuertas 2Q",
      jobs: "Trabajos (configs)",
      score: "Media (IC 95%)",
    },
  },
  ch3: {
    eyebrow: "Capítulo 3 · Búsqueda de orden para N = 15",
    title: "¿Puede el circuito de Shor superar al azar?",
    lead:
      "En 209 ejecuciones de IBM, el circuito corto de base 4 superó al azar. Las bases 2 y 7 quedaron cerca del azar. Un acierto significa hallar la longitud de un ciclo con una sola medición.",
    rangeTitle: "¿Por qué cambiar de base?",
    baseLabel: "Elige una base",
    registerLabel: "Cúbits de conteo (M)",
    backendLabel: "Ver resultados de",
    blindfoldCard: "Aciertos por azar",
    hardwareCard: "Éxito medido",
    signalCard: "Señal normalizada",
    t1MagnetTitle: "¿Por qué la señal puede bajar de 0%?",
    t1MagnetDesc:
      "Una posible causa es que los cúbits se relajen hacia cero. Una secuencia de ceros no permite recuperar el orden.",
    smolinNote:
      "La base 4 usa un circuito corto. Su resultado no permite anticipar el rendimiento de los circuitos más largos de orden 4.",
    controlTitle: "¿Cuánto influyen los ajustes de ejecución?",
    switchTwirling: "Aleatorización de compuertas",
    switchDd: "Desacoplamiento dinámico (DD)",
    on: "Sí",
    off: "No",
    settings: { twdd: "Ambos", tw: "Solo twirl", dd: "Solo DD", none: "Ninguno" },
    observations: {
      twdd: "Con los ajustes originales, la media quedó cerca del azar. Prueba a desactivar la aleatorización.",
      tw: "Con solo aleatorización, la media superó el azar, pero quedó por debajo de la obtenida con solo DD.",
      dd: "Con solo DD, la media se acercó a la más alta. Su rango se solapó con el de ambos ajustes desactivados.",
      none: "Esta fue la media más alta del lote. Con solo DD se obtuvo una media cercana.",
    },
    samplerNote: "Activar la aleatorización también cambió el método de muestreo de IBM. Esta prueba no permite aislar el efecto de la aleatorización.",
    methodsTitle: "Qué hace cada ajuste y cómo leer los rangos",
    twirlingInfo: "Varía la aplicación de las compuertas al azar para reducir errores sistemáticos sin alterar el cálculo previsto.",
    ddInfo: "Añade pulsos durante los períodos de inactividad para proteger el estado de los cúbits.",
    controlScope: "Un solo lote en IBM Kingston con el mismo circuito y la misma asignación de cúbits. La columna N.º indica cuántas ejecuciones se hicieron con cada ajuste, con 1024 mediciones por ejecución. Conviene repetir la prueba si se cambia de circuito o procesador.",
  },
  ch4: {
    eyebrow: "Capítulo 4 · Contexto más allá de nuestras corridas",
    title: "¿Qué hace falta para aumentar la escala?",
    lead:
      "Distingue el tiempo de espera del tiempo en el procesador. Luego compara las mediciones con otros experimentos y estimaciones.",
    partATitle: "1 · ¿En qué se fueron nueve minutos?",
    partALead:
      "La mediana de espera en IBM fue de 526.4 segundos. Amplía el gráfico para ver el tiempo de ejecución del circuito.",
    zoomOutBtn: "Tiempo total",
    zoomInBtn: "Ampliar los 4.92 s de actividad",
    ibmTotalSummary:
      "4,582.0 s totales de uso QPU reportado en IBM en 2,289 trabajos con RU (mediana 1.972 s/trabajo; 0.270 s ejecución del circuito + ~1.70 s sobrecarga del proveedor) + 816 s enteros en 404 trabajos previos de ibm_fez.",
    braketSeparateNote:
      "Reportado por separado (no comparable con el uso QPU aislado de IBM): las marcas de Amazon Braket combinan cola, compilación y ejecución.",
    partBTitle: "2 · ¿Qué hizo posibles los experimentos más grandes?",
    partBLead:
      "Elige un estudio para ver qué se midió y qué limita la comparación.",
    filterAll: "Todos",
    xrayOpen: "Ver detalles",
    xrayClose: "Ocultar detalles",
    preprintBadge: "Preprint",
    xrayHiddenLabel: "Cómo lo lograron",
    xrayGapLabel: "Qué queda por resolver",
    partCTitle: "3 · De las mediciones a las estimaciones",
    partCLead:
      "Las barras azules muestran los circuitos ejecutados. Las naranjas indican estimaciones condicionales para máquinas con corrección de errores.",
    zoomLevels: [
      { id: "empirical", label: "×1 · Nuestras corridas (4–11q)", maxQ: 20 },
      { id: "ecc", label: "×1,000 · ECC-256 (~20k)", maxQ: 30000 },
      { id: "rsa", label: "×100,000 · RSA-2048 (<1M)", maxQ: 1200000 },
    ],
    physVsLogTitle: "Empaquetado de cúbits físicos en cúbits lógicos",
    physVsLogDesc:
      "En arquitecturas tolerantes a fallos, decenas o cientos de cúbits físicos ruidosos trabajan junto a decodificación clásica continua para proteger un solo cúbit lógico confiable.",
    milestonesTitle: "4 hitos científicos a vigilar (en lugar de un reloj apocalíptico)",
    aesFootnote:
      "Nota sobre primitivas simétricas (AES-128 / SHA-2): un ataque con Grover exige circuitos reversibles del cifrado, registros auxiliares masivos y profundidad serial extrema: un perfil muy distinto al de factorización.",
  },
  ch5: {
    eyebrow: "Capítulo 5 · Riesgo en el tiempo (Mosca X + Y > Z)",
    title: "¿Cuándo tendría que migrar tu equipo?",
    lead:
      "Elige un ejemplo y ajusta los años. Tú defines el horizonte. Las pruebas de hardware no permiten predecir esa fecha.",
    presetLabel: "1 · Elige un escenario",
    sliderX: "Mantener los datos en secreto (X)",
    sliderY: "Completar la migración (Y)",
    sliderZ: "Horizonte hipotético (Z)",
    yearsUnit: "a",
    defensesHeading: "2 · Prueba medidas con supuestos ilustrativos",
    defenses: [
      {
        key: "hybridTlsM1",
        badge: "M1 · RFC 10024",
        label: "TLS híbrido para tráfico nuevo",
        effect: "Supone un año de despliegue para el transporte.",
      },
      {
        key: "rewrapArchivesM2M5",
        badge: "M2 / M5 · FIPS 203",
        label: "Renovar la protección de claves de archivo",
        effect: "Usa el 40% de X más el tiempo de despliegue.",
      },
      {
        key: "stagePkiSigningM3M4",
        badge: "M3 / M4 · FIPS 204/205",
        label: "Migrar certificados y firmas por etapas",
        effect: "Supone un despliegue del 65% de Y.",
      },
      {
        key: "auditSymmetricM6M8",
        badge: "M6–M8",
        label: "Auditar cifrado y dependencias",
        effect: "Solo actualiza el estado de los módulos.",
      },
    ],
    verdictAtRisk: "de solapamiento",
    verdictSafe: "Sin solapamiento en este escenario",
    overlapDesc: "años de solapamiento donde X + Y supera el Z probado",
    boardTitle: "Estado por módulo",
    boardStates: {
      exposed: "Expuesto a captura",
      bottleneck: "Cuello de despliegue",
      mitigated: "Defensa activa",
      review: "Verificar y vigilar",
    },
    sweepTitle: "3 · Compara otros horizontes",
    sweepBaseline: "Base",
    sweepWithDefenses: "Tu plan",
    sweepSafe: "Sin solapamiento",
    sweepRisk: "Solapamiento",
    copyBrief: "Copiar resumen",
    copiedBrief: "¡Copiado al portapapeles!",
    disclaimer:
      "Estos ejemplos exploran supuestos de tiempo. Las 2,919 ejecuciones solo miden el rendimiento de los circuitos.",
  },
  ch6: {
    eyebrow: "Capítulo 6 · Honestidad científica y reproducibilidad",
    title: "¿Qué demostraron los experimentos?",
    lead:
      "Revisa los límites del estudio, verifica un cálculo o consulta los datos de origen.",
    supportedTitle: "Qué medimos",
    notClaimedTitle: "Qué no podemos inferir",
    supportedItems: [
      "Los circuitos sin codificación de QFT, estimación de fase, Shor (N=15) y Grover se degradaron fuertemente entre 4 y 11 cúbits en los procesadores evaluados a finales de 2026.",
      "Los resultados de Shor (N=15) dependieron marcadamente tanto de la compilación por base (orden 2 a=4 vs. orden 4 a=2,7) como de la configuración de ejecución en ibm_kingston.",
      "En 2,289 trabajos de IBM con RU, el uso QPU reportado sumó 4,582.0 s (mediana 1.972 s/trabajo; 0.270 s ejecución del circuito), mientras la espera en cola (mediana 526.4 s) dominó el tiempo total.",
      "Separar mediciones de hardware ruidoso de la arquitectura M1–M8, el criterio de Mosca y los estándares NIST/IETF aclara prioridades inmediatas de migración.",
    ],
    notClaimedItems: [
      "NO predice un año del Día Q (Z) ni fija un plazo seguro para postergar la migración criptográfica.",
      "NO establece un ranking general entre proveedores (cobertura desigual; IonQ aporta 10 trabajos exploratorios de 100 disparos).",
      "NO extrapola recursos ni duración de ataques tolerantes a fallos a partir de ejecuciones ruidosas sin codificación.",
      "Contiene CERO modelos predictivos QAQS/ML, CERO mezcla con datasets heredados y CERO precios o tarifas comerciales.",
    ],
    formulaTitle: "Verifica un cálculo",
    formulaLead: "Elige un ejemplo para comparar su éxito con el nivel esperado por azar.",
    provenanceTitle: "Cohorte de hardware, pila de software y procedencia SHA-256",
    provenanceToggleShow: "Desplegar Tablas 7–8 y sumas SHA-256",
    provenanceToggleHide: "Ocultar detalles de procedencia",
    cohortHeading: "Tabla 7 · Corpus congelado de hardware (29 oct – 6 dic 2026)",
    softwareHeading: "Tabla 8 · Software de ejecución registrado",
    shaHeading: "Sumas SHA-256 de los archivos congelados de entrada",
    footerNote:
      "Consulta el artículo, los datos o el tablero de la tesis QAQS.",
  },
};
