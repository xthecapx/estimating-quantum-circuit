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
      { id: "ch3", num: "03", short: "N=15", title: "Factorizar 15: titulares vs. realidad", paperRef: "Resultados §3 · Fig. 3, T3" },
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
    headlineHook: "No confíes en tendencias virales sobre cuántica en X ni en titulares exagerados: explora el estado real y medido del hardware cuántico hoy.",
    subtitle:
      "Esta es la versión interactiva de nuestro estudio científico. Juega directamente con 2,919 ejecuciones reales en IBM, Rigetti e IonQ, observa cómo golpean las amenazas cuánticas a un sistema en producción y evalúa el riesgo de migración sin relojes apocalípticos.",
    sourceNote:
      "Edición interactiva ligera · Todos los datos provienen de papers/quantum-security-ground-truth/artifacts (cero llamadas QPU, cero modelos QAQS/ML, cero precios comerciales).",
    mapHeading: "Cómo conecta esta guía interactiva con el artículo",
    mapLead:
      "¿Primera vez explorando la computación cuántica? Empieza aquí. Cada sección convierte una parte del estudio en una demostración visual en lenguaje sencillo y señala las figuras y tablas exactas del PDF.",
    mapCards: [
      {
        id: "ch1",
        num: "01",
        title: "Una app en la nube bajo ataque cuántico",
        whatYouDo:
          "Sigue una petición normal desde el usuario hasta un respaldo, descubre qué candados digitales protegen cada paso y mira cómo impactan futuros ataques cuánticos y las nuevas defensas.",
        paperRef: "Artículo § Resultados 1 · Mapa del sistema (Fig. 1 y Tabla 1)",
      },
      {
        id: "ch2",
        num: "02",
        title: "Hardware real frente al ruido (2,919 pruebas)",
        whatYouDo:
          "Compara circuitos simples frente a cálculos profundos de seguridad, descarta los aciertos por puro azar y explora 2,919 pruebas reales en IBM, Rigetti e IonQ.",
        paperRef: "Artículo § Resultados 2 · Pruebas en hardware (Fig. 2 y Tabla 2)",
      },
      {
        id: "ch3",
        num: "03",
        title: "¿Pueden los chips actuales factorizar 15?",
        whatYouDo:
          "Descubre por qué factorizar 15 parece fácil con un atajo matemático, por qué los casos reales colapsan en ruido y cómo los filtros de error en IBM Kingston recuperan parte de la señal.",
        paperRef: "Artículo § Resultados 3 · Factorizar 15 (Fig. 3 y Tabla 3)",
      },
      {
        id: "ch4",
        num: "04",
        title: "De esperas de 9 minutos a romper el cifrado",
        whatYouDo:
          "Observa qué fracción mínima ocurre realmente en el chip, analiza con Rayos X 9 estudios famosos para detectar atajos y dimensiona la brecha hacia millones de cúbits.",
        paperRef: "Artículo § Resultados 4 y Discusión · Tiempos y escala (Tablas 4–6)",
      },
      {
        id: "ch5",
        num: "05",
        title: "Planifica tu migración sin adivinar una fecha",
        whatYouDo:
          "Combina cuánto tiempo deben mantenerse secretos tus datos con los años que toma actualizar sistemas, prueba distintos plazos, activa defensas modernas y exporta un resumen.",
        paperRef: "Artículo § Intro. y Discusión · Riesgo temporal y estándares",
      },
      {
        id: "ch6",
        num: "06",
        title: "Verifica nuestros límites, fórmulas y datos",
        whatYouDo:
          "Revisa con claridad qué demuestra el estudio y qué no afirma, prueba las fórmulas exactas con resultados reales y comprueba las huellas digitales de integridad del conjunto abierto.",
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
    trapsSliderHint: "← Arrastra el deslizador o haz clic en una postura →",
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
    title: "Observa cómo habla tu sistema — y cómo lo golpean las amenazas cuánticas",
    lead:
      "Antes de memorizar códigos criptográficos, observa una comunicación real en la nube desde el usuario hasta los respaldos. Luego revela el mapa M1–M8 del artículo y activa las amenazas visuales sobre los cables para ver qué cae y qué resiste.",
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
        title: "Paso 1 · Conectar y verificar identidad",
        desc: "El dispositivo comprueba la credencial del servidor (certificado) y abre un túnel cifrado mediante intercambio de clave pública.",
      },
      {
        title: "Paso 2 · Autenticar y validar sesión",
        desc: "El acceso verifica el hash con sal de la contraseña; el control de sesiones valida tu token en cada llamada a la API.",
      },
      {
        title: "Paso 3 · Cifrar datos y envolver claves",
        desc: "El registro sensible se cifra con criptografía simétrica rápida (AES-256) en la base de datos mientras la bóveda maestra envuelve su clave.",
      },
      {
        title: "Paso 4 · Archivar por 15 años y firmar actualizaciones",
        desc: "Los respaldos regulados pasan a archivo de largo plazo con claves envueltas, y las actualizaciones firmadas protegen código y firmware.",
      },
    ],
    threatModes: {
      none: {
        label: "Sin capa de amenaza",
        desc: "Comunicación cotidiana normal. Haz clic en cualquier componente para ver su ficha criptográfica.",
      },
      hndl: {
        label: "Cosechar hoy, descifrar después (Hoy)",
        desc: "Un espía pasivo copia el handshake TLS del túnel (M1) y claves envueltas robadas (M2/M5) en su bóveda de captura para esperar un QPU futuro. Nota cómo las autenticaciones pasadas en M3/M4 rebotan: no se falsifican retroactivamente.",
      },
      shor: {
        label: "Onda de Shor (FTQC futuro — Clave pública)",
        desc: "La búsqueda de periodo de Shor rompe las cerraduras asimétricas en M1–M5: descifra claves grabadas (M1/M2/M5) y permite falsificar certificados M3 y raíces de firmware M4 si no se migraron.",
      },
      grover: {
        label: "Haz de Grover (FTQC futuro — Simétrico)",
        desc: "El haz cuadrático de Grover choca contra el grueso muro simétrico de 256 bits en M6 (AES-256), M7 (SHA/Argon2id) y M8 (MAC): mucho más difícil que Shor, aunque M6 y M8 heredan riesgo de sus enlaces públicos en M1/M3/M5.",
      },
    },
    pqcToggleLabel: "Activar escudos PQC (ML-KEM híbrido + Envoltorio PQC + ML-DSA/SLH-DSA)",
    pqcActiveNote:
      "Escudos activos: ML-KEM híbrido (RFC 10024) sella el handshake M1 para que el tráfico grabado sea ilegible, el envoltorio PQC protege nuevas claves en M2/M5 y ML-DSA/SLH-DSA refuerzan M3/M4.",
    envelopeZoomTitle: "Dentro de un respaldo envuelto (Por qué AES-256 solo no basta)",
    envelopeZoomLead:
      "Aunque el contenido use AES-256 resistente, envolver la clave AES con RSA/ECC permite a Shor abrir el sobre exterior.",
    envelopeOuterRsa: "Cerradura externa: Envoltorio RSA / ECC (vulnerable a Shor)",
    envelopeOuterPqc: "Cerradura externa: Envoltorio ML-KEM / PQC (Sellado)",
    envelopeInnerAes: "Caja fuerte interna: Carga AES-256 (muro cuadrático ante Grover)",
    envelopeVerdictBroken: "Sobre RSA abierto → el atacante obtiene la clave AES-256 sin tener que romper AES.",
    envelopeVerdictSafe: "Envoltorio PQC intacto → el respaldo capturado permanece sellado.",
    legend: {
      capture: "Exposición a captura (M1, M2)",
      trust: "Infraestructura de confianza (M3, M4, M5)",
      review: "Revisión de algoritmos y dependencias (M6, M7, M8)",
      runtimePath: "Flechas sólidas: flujo de ejecución y datos",
      trustPath: "Flechas punteadas: dependencias de confianza y ciclo de claves",
    },
    dossier: {
      heading: "Ficha del módulo",
      everydayLabel: "En software cotidiano",
      primitivesLabel: "Primitivas típicas",
      threatLabel: "Amenaza cuántica (por primitiva)",
      retroLabel: "Riesgo de captura retroactiva",
      priorityLabel: "Prioridad de migración",
      standardLabel: "Estándar NIST / IETF",
      bottleneckLabel: "Realidad de ingeniería",
      tapPrompt: "Haz clic en cualquier componente de la simulación superior para inspeccionar su ficha completa.",
    },
  },
  ch2: {
    eyebrow: "Capítulo 2 · Escalabilidad empírica (2,919 ejecuciones)",
    title: "El muro de decaimiento: por qué 156 cúbits ≠ 156 cúbits útiles",
    lead:
      "El conteo nominal de cúbits físicos oculta lo que realmente degrada los circuitos hoy: la profundidad de compuertas de dos cúbits y el ruido. Compara un circuito ancho y poco profundo contra uno estrecho y profundo, y explora todo el corpus.",
    raceTitle: "Prueba interactiva: Ancho y corto vs. Estrecho y profundo",
    racePrompt: "¿Qué circuito real en IBM Fez conserva mayor tasa de éxito?",
    raceChoices: [
      { id: "ghz", label: "Estado GHZ de 20 cúbits (19 compuertas 2Q)" },
      { id: "bv", label: "Bernstein–Vazirani de 15 cúbits (≤32 compuertas 2Q)" },
      { id: "grover", label: "Búsqueda de Grover de 5 cúbits (517 compuertas 2Q medianas)" },
    ],
    raceReveal: "Lanzar pulso de señal",
    raceCorrect: "¡Exacto! El ancho por sí solo no es el cuello de botella: lo es la profundidad de compuertas entrelazantes.",
    raceSurprise: "¡Sorpresa! Grover de 5 cúbits tiene ~27× más compuertas de dos cúbits que GHZ de 20 cúbits, destruyendo su señal.",
    raceLaneMeta: {
      qubits: "cúbits",
      gates: "compuertas 2Q",
      depth: "profundidad",
      success: "éxito medido",
    },
    floorTitle: "Intuición visual: por qué el éxito crudo engaña en circuitos pequeños",
    floorLead:
      "En estimación de fase de 3 cúbits, 3 de 4 salidas cuentan como acierto: el azar puro ya logra 75% (p_U = 0.75). Retira los 75 puntos gratuitos para ver la señal real.",
    floorToggleRaw: "Mostrando éxito crudo (96.0%)",
    floorToggleAdj: "Azar restado → 83.9% corregido por azar",
    floorBtnPeel: "Quitar aciertos al azar",
    floorBtnRestore: "Mostrar cuadrícula cruda de 100 puntos",
    floorLegendChance: "75 puntos acertados por puro azar (p_U = 75%)",
    floorLegendGain: "21 puntos ganados por señal cuántica real",
    floorLegendMiss: "4 disparos fallidos",
    explorerTitle: "Explorador interactivo del corpus congelado",
    tabs: {
      stack: "Pila de búsqueda de orden · IBM (Fig. 2a)",
      providers: "Entre proveedores · QFT SR (Fig. 2b)",
      cohorts: "Las 34 cohortes backend–algoritmo (Tabla 2)",
    },
    metricRaw: "Éxito crudo (p̂)",
    metricAdj: "Corregido por azar (p̂_adj)",
    showBands: "Mostrar bandas mín–máx observadas",
    ionqCaveat:
      "Nota descriptiva: IonQ Forte-1 ejecutó 1 trabajo exploratorio de 100 disparos por ancho (3–6q, 10 trabajos en total). Su alta fidelidad en circuitos pequeños refleja conectividad total, no una ley de escalado ni un ranking entre proveedores.",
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
    title: "Laboratorio Shor N = 15: ¿supera el hardware real a una venda en los ojos?",
    lead:
      "Factorizar 15 es la demostración más famosa de la computación cuántica y su ilusión óptica más fácil. Ajusta la base y el registro contador para comparar 209 ejecuciones históricas de IBM frente al azar puro, y prueba el panel de control en Kingston.",
    rangeTitle: "La prueba a ciegas (209 trabajos históricos en IBM Heron r2)",
    baseLabel: "Elige la base a (para N = 15)",
    baseOptions: [
      { a: 4, title: "a = 4 (Atajo · orden r = 2)", note: "59–115 compuertas 2Q · permutación corta" },
      { a: 2, title: "a = 2 (General · orden r = 4)", note: "153–225 compuertas 2Q · aritmética modular" },
      { a: 7, title: "a = 7 (General · orden r = 4)", note: "1,096–1,167 compuertas 2Q · profundidad ~4,000" },
    ],
    registerLabel: "Ancho del registro contador (M cúbits)",
    backendLabel: "Procesador IBM",
    blindfoldCard: "Línea base de azar uniforme (p_U)",
    hardwareCard: "Hardware real IBM (Éxito crudo p̂)",
    signalCard: "Señal normalizada (100 · ŝ)",
    signalHelp: "0% = indistinguible del azar uniforme · 100% = QPU ideal sin ruido (p_I = 0.5)",
    t1MagnetTitle: "¿Por qué la señal puede bajar de 0%?",
    t1MagnetDesc:
      "La relajación energética T₁ en cúbits superconductores sesga las mediciones hacia la cadena todo ceros (000…0), que falla la recuperación por fracciones continuas y empuja la señal ligeramente por debajo del azar uniforme.",
    smolinNote:
      "Crítica de Smolin et al. en vivo: reportar solo el atajo corto a = 4 (hasta 39.5%) ocultando el colapso de orden 4 (a = 2 y a = 7 cerca de 0%) exagera la capacidad real de búsqueda de orden.",
    controlTitle: "Panel de control de hardware: conmuta las opciones de ejecución (Fig. 3b)",
    controlLead:
      "Mismo chip (ibm_kingston), mismo circuito (SHOR-N15-A2-M3, 1,024 disparos/trabajo), un solo lote: solo cambian las opciones de supresión de errores.",
    switchTwirling: "Gate Twirling",
    switchDd: "Desacoplamiento dinámico (DD)",
    on: "ACTIVO",
    off: "APAGADO",
    samplerLampOn: "Cambio de ruta del sampler: activar twirling también cambió la implementación remota del sampler en IBM, por lo que compara la configuración completa y no solo pulsos de twirling.",
    samplerLampOff: "Ruta estándar del sampler activa (twirling apagado).",
    controlCaveat:
      "Control descriptivo únicamente (n = 2 por brazo con supresión, n = 4 con ambos apagados) en M = 3 sobre un solo chip. Demuestra que todo benchmark debe reportar y validar su configuración de ejecución.",
  },
  ch4: {
    eyebrow: "Capítulo 4 · Contexto más allá de nuestras corridas",
    title: "Salas de espera en la nube, trucos especializados y el salto tolerante a fallos",
    lead:
      "Tres controles esenciales antes de sacar conclusiones: dónde se va el tiempo en la nube cuántica, qué condiciones sostienen los titulares recientes de la literatura y a qué distancia estamos de las estimaciones tolerantes a fallos.",
    partATitle: "1. ¿A dónde se fueron 9 minutos? (Tiempo en la nube · Tabla 4)",
    partALead:
      "En los 2,693 trabajos de IBM, esperar en cola dominó completamente frente a la ejecución cuántica real. No se modelan tarifas comerciales: solo duraciones físicas y presupuestos de disparos.",
    zoomOutBtn: "Vista completa (526.4 s en cola)",
    zoomInBtn: "Ampliar la franja cuántica de 0.27 s",
    ibmTotalSummary:
      "4,582.0 s totales de uso QPU reportado en IBM en 2,289 trabajos con RU (mediana 1.972 s/trabajo; 0.270 s ejecución del circuito + ~1.70 s sobrecarga del proveedor) + 816 s enteros en 404 trabajos previos de ibm_fez.",
    braketSeparateNote:
      "Reportado por separado (no comparable con el uso QPU aislado de IBM): las marcas de Amazon Braket combinan cola, compilación y ejecución.",
    partBTitle: "2. Rayos X de titulares: cómo leer estudios cuánticos con criterio (Tabla 5)",
    partBLead:
      "Nuestras mediciones no son un techo universal del hardware. Otros experimentos alcanzan más cúbits mediante técnicas específicas: pulsa Rayos X en cualquier estudio para ver la condición detrás del titular.",
    filterAll: "Todos",
    xrayOpen: "Ver Rayos X",
    xrayClose: "Ocultar Rayos X",
    preprintBadge: "Preprint",
    xrayHiddenLabel: "Qué permitió escalarlo:",
    xrayGapLabel: "Por qué aún no es criptoanálisis general:",
    partCTitle: "3. Zoom hacia la escala tolerante a fallos (Tabla 6)",
    partCLead:
      "Todas nuestras 2,919 ejecuciones usaron cúbits físicos sin codificación. Los ataques criptoanalíticos condicionales requieren cúbits lógicos con corrección de errores: cambia el zoom para dimensionar la brecha.",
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
    title: "Defiende tu propio sistema ante futuros inciertos",
    lead:
      "Como nadie sabe cuándo llegará la capacidad criptoanalítica tolerante a fallos (Z), la buena ingeniería evalúa sensibilidad en vez de adivinar una fecha. Elige un perfil, mueve los controles y activa defensas NIST/IETF reales.",
    presetLabel: "Elige perfil de sistema",
    sliderX: "Vida de confidencialidad de los datos (X)",
    sliderY: "Tiempo de migración de infraestructura (Y)",
    sliderZ: "Horizonte hipotético de sensibilidad (Z — NO es un pronóstico)",
    yearsUnit: "a",
    defensesHeading: "Activa defensas de ingeniería",
    defenses: [
      {
        key: "hybridTlsM1",
        badge: "M1 · RFC 10024",
        label: "Desplegar ML-KEM híbrido en TLS 1.3",
        effect: "Cierra de inmediato la captura de nuevo tráfico.",
      },
      {
        key: "rewrapArchivesM2M5",
        badge: "M2 / M5 · FIPS 203",
        label: "Inventariar y reenvolver claves de archivos y bóvedas",
        effect: "Reduce la exposición por envoltorios RSA/ECC.",
      },
      {
        key: "stagePkiSigningM3M4",
        badge: "M3 / M4 · FIPS 204/205",
        label: "Iniciar CBOM y probar PKI / firma de firmware",
        effect: "Recorta el tiempo efectivo de despliegue (Y).",
      },
      {
        key: "auditSymmetricM6M8",
        badge: "M6–M8",
        label: "Auditar AES-256, Argon2id y dependencias aguas arriba",
        effect: "Confirma márgenes simétricos y enlaces heredados.",
      },
    ],
    verdictAtRisk: "Ventana de exposición retroactiva detectada",
    verdictSafe: "Cubierto bajo este horizonte Z evaluado",
    overlapDesc: "años de solapamiento donde X + Y supera el Z probado",
    boardTitle: "Estado en vivo de defensas M1–M8",
    boardStates: {
      exposed: "Expuesto a captura",
      bottleneck: "Cuello de despliegue",
      mitigated: "Defensa activa",
      review: "Verificar y vigilar",
    },
    sweepTitle: "Barrido de incertidumbre: ¿resiste tu plan bajo distintos horizontes Z?",
    sweepBaseline: "Sin defensas",
    sweepWithDefenses: "Con tus defensas",
    sweepSafe: "Cubierto",
    sweepRisk: "Solapamiento",
    copyBrief: "Copiar resumen en Markdown",
    copiedBrief: "¡Copiado al portapapeles!",
    disclaimer:
      "Recordatorio: Z es un parámetro interactivo de sensibilidad, nunca una predicción. Nuestros 2,919 trabajos ruidosos no estiman Z, X ni Y; las prioridades provienen del modelo de Mosca, estándares NIST y literatura de sistemas.",
  },
  ch6: {
    eyebrow: "Capítulo 6 · Honestidad científica y reproducibilidad",
    title: "Qué respalda este estudio — y qué NO afirma explícitamente",
    lead:
      "La divulgación rigurosa separa claramente la evidencia medida de la especulación. Inspecciona nuestros límites, prueba las ecuaciones exactas con filas reales del corpus y verifica las sumas SHA-256.",
    supportedTitle: "Respaldado por nuestros 2,919 trabajos en la nube",
    notClaimedTitle: "Explícitamente NO afirmado por este estudio",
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
    formulaTitle: "Inspector interactivo de fórmulas (definiciones exactas del artículo)",
    formulaLead: "Elige una medición real del corpus para ver cada ecuación calcularse en vivo.",
    provenanceTitle: "Cohorte de hardware, pila de software y procedencia SHA-256",
    provenanceToggleShow: "Desplegar Tablas 7–8 y sumas SHA-256",
    provenanceToggleHide: "Ocultar detalles de procedencia",
    cohortHeading: "Tabla 7 · Corpus congelado de hardware (29 oct – 6 dic 2026)",
    softwareHeading: "Tabla 8 · Software de ejecución registrado",
    shaHeading: "Sumas SHA-256 de los archivos congelados de entrada",
    footerNote:
      "Versión interactiva ligera construida desde papers/quantum-security-ground-truth/artifacts/. ¿Buscas los modelos predictivos QAQS de la tesis doctoral?",
  },
};
