import type { FtqcEstimate, PublishedStudy, SecurityModule } from "./types";

/**
 * M1–M8 production software security decomposition (Fig. 1 & Table 1 of main.tex).
 * Kept bilingual so Chapter 1's visual communication simulation and Module Dossier stay synchronized.
 */
export const SECURITY_MODULES: SecurityModule[] = [
  {
    id: "M1",
    category: "capture",
    shortEverydayName: { en: "Tunnel", es: "Túnel" },
    everydayName: { en: "Encrypted Tunnel", es: "Túnel cifrado" },
    formalName: { en: "Transport Layer", es: "Capa de transporte" },
    everydayRole: {
      en: "Protects traffic moving between browsers, mobile apps, VPNs, and APIs.",
      es: "Protege el tráfico entre navegadores, apps móviles, VPN y API.",
    },
    primitives: "ECDHE (TLS 1.3, VPN); legacy RSA key transport (TLS 1.2); AES-256 / ChaCha20",
    quantumThreat: {
      en: "Shor breaks ECDHE and legacy RSA key exchange; Grover gives only quadratic speedup on AES-256/ChaCha20.",
      es: "Shor rompe ECDHE y el transporte RSA heredado; Grover solo ofrece aceleración cuadrática sobre AES-256/ChaCha20.",
    },
    retroactiveCapture: {
      en: "Yes — recorded encrypted traffic can be stored today and decrypted later if session keys rely on ECDHE or RSA.",
      es: "Sí — el tráfico cifrado capturado hoy puede guardarse y descifrarse luego si las claves dependen de ECDHE o RSA.",
    },
    retroactiveRisk: "yes",
    shorExposure: "direct",
    groverExposure: "direct",
    migrationPriority: { en: "Critical (hybrid KEM first)", es: "Crítica (KEM híbrido primero)" },
    pqcTarget: {
      en: "Hybrid ECDHE + ML-KEM (NIST FIPS 203) in TLS 1.3 via IETF RFC 10024",
      es: "ECDHE híbrido + ML-KEM (NIST FIPS 203) en TLS 1.3 según IETF RFC 10024",
    },
    bottleneckNote: {
      en: "Replacing TLS after traffic capture cannot protect already recorded sessions; verify client codepoints and handshake fragmentation.",
      es: "Cambiar TLS después de una captura no protege sesiones pasadas; hay que validar compatibilidad y fragmentación del handshake.",
    },
  },
  {
    id: "M2",
    category: "capture",
    shortEverydayName: { en: "Backups", es: "Respaldos" },
    everydayName: { en: "15-Year Backup Locker", es: "Archivo de largo plazo" },
    formalName: { en: "Long-Term Archives", es: "Archivos de largo plazo" },
    everydayRole: {
      en: "Retains regulated records, backups, and legal data across years or decades.",
      es: "Conserva registros regulados, respaldos y datos legales durante años o décadas.",
    },
    primitives: "RSA / ECC key wrapping & signatures; AES-256 bulk encryption",
    quantumThreat: {
      en: "Shor breaks RSA/ECC key wrappers and archive signatures; Grover gives quadratic speedup on AES-256 bulk cipher.",
      es: "Shor rompe envoltorios de clave y firmas RSA/ECC; Grover solo da aceleración cuadrática sobre AES-256.",
    },
    retroactiveCapture: {
      en: "Yes — even AES-256 archives stay exposed if an adversary copied an RSA/ECC-wrapped data key.",
      es: "Sí — incluso un archivo AES-256 queda expuesto si el atacante copió su clave envuelta con RSA/ECC.",
    },
    retroactiveRisk: "yes",
    shorExposure: "direct",
    groverExposure: "direct",
    migrationPriority: { en: "Critical (rewrap / protect early)", es: "Crítica (reenvolver / proteger pronto)" },
    pqcTarget: {
      en: "PQC key wrapping (ML-KEM / symmetric KEKs) + ML-DSA / SLH-DSA archive integrity",
      es: "Envoltorio de claves PQC (ML-KEM / KEK simétricas) + integridad con ML-DSA / SLH-DSA",
    },
    bottleneckNote: {
      en: "Rewrapping keys later cannot revoke an adversary's earlier copy of a vulnerable RSA/ECC key wrapper.",
      es: "Reenvolver claves después no revoca una copia previa que un adversario ya haya robado.",
    },
  },
  {
    id: "M3",
    category: "trust",
    shortEverydayName: { en: "ID Certs", es: "Certificados" },
    everydayName: { en: "ID Badge Checker", es: "Verificador de identidad" },
    formalName: { en: "Identity & Certificates", es: "Identidad y certificados" },
    everydayRole: {
      en: "Proves a server, service, or user is genuine via X.509 certificates, SSH keys, and signed tokens.",
      es: "Verifica que un servidor, servicio o usuario sea legítimo mediante X.509, SSH y tokens firmados.",
    },
    primitives: "RSA, ECDSA, Ed25519 (X.509 PKI, SSH, signed JWT/OAuth tokens)",
    quantumThreat: {
      en: "Shor can forge asymmetric keys and signatures once fault-tolerant quantum computers exist.",
      es: "Shor podrá falsificar claves y firmas asimétricas cuando existan computadores cuánticos tolerantes a fallos.",
    },
    retroactiveCapture: {
      en: "No — ephemeral authentication that already happened cannot be retroactively forged.",
      es: "No — una autenticación efímera pasada no se puede falsificar retroactivamente.",
    },
    retroactiveRisk: "no",
    shorExposure: "direct",
    groverExposure: "none",
    migrationPriority: { en: "High (extended PKI lead time)", es: "Alta (largo tiempo de transición PKI)" },
    pqcTarget: {
      en: "ML-DSA (FIPS 204) / SLH-DSA (FIPS 205) with staged hybrid PKI validation",
      es: "ML-DSA (FIPS 204) / SLH-DSA (FIPS 205) con validación escalonada de PKI híbrida",
    },
    bottleneckNote: {
      en: "Urgency comes from multi-year coordination across CAs, browsers, APIs, and larger certificate chains — not retroactive decryption.",
      es: "La urgencia nace de coordinar durante años CA, clientes, API y cadenas de certificados más grandes, no del descifrado retroactivo.",
    },
  },
  {
    id: "M4",
    category: "trust",
    shortEverydayName: { en: "Updates", es: "Firmas" },
    everydayName: { en: "Update Wax Seal", es: "Sello de actualizaciones" },
    formalName: { en: "Software Signing", es: "Firma de software" },
    everydayRole: {
      en: "Certifies that code releases, containers, and device firmware were not tampered with.",
      es: "Garantiza que lanzamientos de código, contenedores y firmware no fueron alterados.",
    },
    primitives: "RSA, ECDSA, Ed25519 (code, container, and firmware signing)",
    quantumThreat: {
      en: "Shor breaks asymmetric signing keys, enabling forged software or firmware updates in the future.",
      es: "Shor rompe claves de firma asimétrica, permitiendo falsificar actualizaciones o firmware en el futuro.",
    },
    retroactiveCapture: {
      en: "Rare — unless confidential firmware payloads were wrapped asymmetrically.",
      es: "Rara — salvo que el firmware confidencial también se haya cifrado con envoltorio asimétrico.",
    },
    retroactiveRisk: "no",
    shorExposure: "direct",
    groverExposure: "none",
    migrationPriority: { en: "High (long hardware root life)", es: "Alta (raíces de hardware muy longevas)" },
    pqcTarget: {
      en: "ML-DSA (FIPS 204) or stateless hash-based SLH-DSA (FIPS 205) in firmware & CI/CD",
      es: "ML-DSA (FIPS 204) o SLH-DSA basado en hash (FIPS 205) en firmware y CI/CD",
    },
    bottleneckNote: {
      en: "Fielded hardware and secure-boot anchors often remain locked to legacy verifiers for a decade or more.",
      es: "El hardware desplegado y las raíces de arranque seguro suelen quedar atados a verificadores heredados durante una década o más.",
    },
  },
  {
    id: "M5",
    category: "trust",
    shortEverydayName: { en: "Key Vault", es: "Bóveda" },
    everydayName: { en: "Master Key Vault", es: "Bóveda maestra de claves" },
    formalName: { en: "Key Management", es: "Gestión de claves" },
    everydayRole: {
      en: "Holds master keys in vaults and HSMs that wrap and protect database and backup keys.",
      es: "Guarda claves maestras en bóvedas y HSM que envuelven y protegen las claves de bases de datos y respaldos.",
    },
    primitives: "RSA / ECC key wrapping; AES-256 key-encryption keys (vaults, HSMs)",
    quantumThreat: {
      en: "Shor breaks RSA/ECC key wrapping; Grover offers quadratic speedup on AES-256 KEKs.",
      es: "Shor rompe el envoltorio RSA/ECC; Grover ofrece aceleración cuadrática sobre KEK AES-256.",
    },
    retroactiveCapture: {
      en: "Yes — if wrapped keys or vault backups are exfiltrated while protected by RSA/ECC.",
      es: "Sí — si se exfiltran claves envueltas o respaldos de la bóveda protegidos por RSA/ECC.",
    },
    retroactiveRisk: "conditional",
    shorExposure: "direct",
    groverExposure: "direct",
    migrationPriority: { en: "High (architectural bottleneck)", es: "Alta (cuello de botella arquitectónico)" },
    pqcTarget: {
      en: "HSM / KMS firmware upgrades supporting FIPS 203/204 + symmetric AES-256 wrapping audit",
      es: "Actualización de HSM/KMS compatible con FIPS 203/204 + auditoría de envoltorios simétricos AES-256",
    },
    bottleneckNote: {
      en: "Centralized dependency: M2 archives and M6 databases inherit M5's wrapping security.",
      es: "Dependencia central: los archivos M2 y las bases de datos M6 heredan la seguridad de envoltorio de M5.",
    },
  },
  {
    id: "M6",
    category: "review",
    shortEverydayName: { en: "Database", es: "Base datos" },
    everydayName: { en: "Live Database", es: "Base de datos activa" },
    formalName: { en: "Bulk Data at Rest", es: "Datos masivos en reposo" },
    everydayRole: {
      en: "Encrypts active databases, disk volumes, and object storage buckets.",
      es: "Cifra bases de datos activas, discos y almacenamiento de objetos.",
    },
    primitives: "AES-256, ChaCha20",
    quantumThreat: {
      en: "Grover gives quadratic speedup only (needs massive reversible cipher circuits); indirect Shor risk via M5 key wrapping.",
      es: "Grover solo da aceleración cuadrática (exige enormes circuitos reversibles); riesgo indirecto de Shor vía M5.",
    },
    retroactiveCapture: {
      en: "No — provided 256-bit symmetric keys and quantum-safe key wrapping in M5 are used.",
      es: "No — siempre que use claves simétricas de 256 bits y envoltorios seguros en M5.",
    },
    retroactiveRisk: "no",
    shorExposure: "inherited",
    groverExposure: "direct",
    migrationPriority: { en: "Review keys & M5 wrappers", es: "Revisar claves y envoltorios M5" },
    pqcTarget: {
      en: "Confirm 256-bit symmetric keys (AES-256 / ChaCha20) and eliminate RSA/ECC wrapping upstream",
      es: "Confirmar claves simétricas de 256 bits (AES-256 / ChaCha20) y eliminar envoltorios RSA/ECC aguas arriba",
    },
    bottleneckNote: {
      en: "Symmetric ciphers are not broken like RSA, but a stolen database key wrapped with RSA still falls to Shor.",
      es: "El cifrado simétrico no cae como RSA, pero una clave de base de datos envuelta con RSA sí cae ante Shor.",
    },
  },
  {
    id: "M7",
    category: "review",
    shortEverydayName: { en: "Passwords", es: "Contraseñas" },
    everydayName: { en: "Password Locker", es: "Bóveda de contraseñas" },
    formalName: { en: "Passwords & Hashes", es: "Contraseñas y hashes" },
    everydayRole: {
      en: "Stores salted password verifiers and cryptographic digests for integrity checks.",
      es: "Almacena verificadores de contraseñas con sal y resúmenes criptográficos de integridad.",
    },
    primitives: "Argon2id, bcrypt; SHA-256 / 384 / 512, SHA-3",
    quantumThreat: {
      en: "Grover preimage / password search and quantum collision bounds on SHA families.",
      es: "Búsqueda de preimagen/contraseñas con Grover y cotas cuánticas de colisión sobre SHA.",
    },
    retroactiveCapture: {
      en: "Not traffic decryption — leaked password hashes risk offline guessing rather than session decryption.",
      es: "No descifra tráfico — los hashes filtrados sufren adivinación sin conexión, no descifrado de sesiones.",
    },
    retroactiveRisk: "no",
    shorExposure: "none",
    groverExposure: "direct",
    migrationPriority: { en: "Review hashes & parameters", es: "Revisar hashes y parámetros" },
    pqcTarget: {
      en: "Memory-hard salted password hashing (Argon2id) + SHA-256/384/512 or SHA-3 parameter review",
      es: "Hashing de contraseñas costoso en memoria con sal (Argon2id) + revisión de parámetros SHA-2/SHA-3",
    },
    bottleneckNote: {
      en: "Follow NIST SP 800-63B-4 guidance; focus on strong salts, memory hardness, and deprecating weak legacy digests.",
      es: "Seguir NIST SP 800-63B-4; priorizar sales fuertes, dureza en memoria y retirar hashes débiles.",
    },
  },
  {
    id: "M8",
    category: "review",
    shortEverydayName: { en: "Sessions", es: "Sesiones" },
    everydayName: { en: "Session Gatekeeper", es: "Control de sesiones" },
    formalName: { en: "App Access & State", es: "Acceso y estado de la app" },
    everydayRole: {
      en: "Checks cookies, API session tokens, and message authentication codes on every request.",
      es: "Verifica cookies, tokens de sesión y códigos MAC en cada solicitud.",
    },
    primitives: "Symmetric MACs (HMAC), random session tokens, inherited signed JWTs",
    quantumThreat: {
      en: "Grover on symmetric MACs (quadratic); inherits Shor exposure if session tokens or transport trust depend on M1/M3.",
      es: "Grover en MAC simétricos (cuadrático); hereda exposición a Shor si depende de firmas M3 o transporte M1.",
    },
    retroactiveCapture: {
      en: "Not directly — inherits trust and capture exposure from M1 and M3.",
      es: "No directamente — hereda confianza y exposición desde M1 y M3.",
    },
    retroactiveRisk: "no",
    shorExposure: "inherited",
    groverExposure: "direct",
    migrationPriority: { en: "Review upstream token signing", es: "Revisar firma de tokens aguas arriba" },
    pqcTarget: {
      en: "Verify symmetric MAC key lengths and coordinate JWT/OIDC signing rollover with M3",
      es: "Verificar longitud de claves MAC simétricas y coordinar migración de firmas JWT/OIDC con M3",
    },
    bottleneckNote: {
      en: "Check token-size limits in headers and cookies before migrating asymmetric JWT signatures to larger PQC signatures.",
      es: "Revisar límites de tamaño en encabezados y cookies antes de migrar JWT a firmas PQC más grandes.",
    },
  },
];

/**
 * Table 5: Selected experimental implementations of cryptanalytically relevant building blocks (through Dec 2026).
 */
export const PUBLISHED_STUDIES: PublishedStudy[] = [
  {
    id: "baumer2024",
    algorithm: "QFT",
    authors: "Bäumer et al.",
    year: 2024,
    preprint: false,
    processor: "IBM superconducting",
    headline: {
      en: "37-qubit dynamic QFT with certified fidelity",
      es: "QFT dinámica de 37 cúbits con fidelidad certificada",
    },
    technique: {
      en: "Mid-circuit measurement, classical feedforward, and feedforward-compensated DD",
      es: "Medición a mitad de circuito, retroalimentación clásica y DD compensado",
    },
    result: {
      en: "Certified process fidelity >50% at 16 qubits and >1% at 37 qubits (QFT followed by measurement).",
      es: "Fidelidad de proceso certificada >50% en 16 cúbits y >1% en 37 cúbits (QFT seguida de medición).",
    },
    xrayCondition: {
      en: "Only applies when QFT is immediately measured — replaces quadratic 2Q gates with sequential measurements + classical corrections.",
      es: "Solo aplica cuando la QFT se mide al final: sustituye compuertas 2Q cuadráticas por mediciones secuenciales y corrección clásica.",
    },
    whyNotGeneral: {
      en: "Cannot preserve a coherent quantum output register for deeper subroutines; not a full round-trip unitary transform.",
      es: "No mantiene un registro cuántico coherente para subrutinas posteriores; difiere de una transformación unitaria ida y vuelta.",
    },
  },
  {
    id: "aumann2026",
    algorithm: "QFT",
    authors: "Aumann et al.",
    year: 2026,
    preprint: true,
    processor: "IBM Heron r3; Rigetti Ankaa-3",
    headline: {
      en: "52-qubit QFT reaching near-unity post-processed success",
      es: "QFT de 52 cúbits con éxito postprocesado cercano al 100%",
    },
    technique: {
      en: "Parity Twine synthesis, native entangling gates, hardware-aware layout & DD, plus separate plurality voting",
      es: "Síntesis Parity Twine, compuertas nativas, layout consciente del chip + DD y votación por pluralidad",
    },
    result: {
      en: "Process fidelity ~1% at 50 qubits on IBM; near-unity post-processed result through 52 qubits via voting across 21 circuit variants.",
      es: "Fidelidad de proceso ~1% en 50 cúbits en IBM; éxito postprocesado cercano a 1 hasta 52 cúbits votando entre 21 variantes.",
    },
    xrayCondition: {
      en: "Raw process fidelity at 50 qubits is ~1%; near-unity success comes from classical plurality voting across 21 circuit variants.",
      es: "La fidelidad cruda en 50 cúbits es ~1%; el éxito casi perfecto proviene de votación clásica por pluralidad sobre 21 variantes.",
    },
    whyNotGeneral: {
      en: "Extra circuit ensembles and classical aggregation do not remove modular-arithmetic depth required for Shor.",
      es: "Multiplicar variantes y agregar clásicamente no resuelve el costo de la aritmética modular de Shor.",
    },
  },
  {
    id: "coote2026",
    algorithm: "QFT",
    authors: "Coote et al.",
    year: 2026,
    preprint: true,
    processor: "IBM Heron r3 (ibm_boston)",
    headline: {
      en: "100-qubit approximate QFT recovers target frequency",
      es: "QFT aproximada de 100 cúbits recupera la frecuencia correcta",
    },
    technique: {
      en: "Linear-neighbor convolutional approximate QFT, rotation truncation, layout selection, and DD",
      es: "QFT aproximada convolucional de vecinos lineales, truncamiento de rotaciones, selección de layout y DD",
    },
    result: {
      en: "Readout-mitigated process fidelity 11.4% at 50q and 1.8% at 80q; correct frequency remained the modal outcome at 100q.",
      es: "Fidelidad mitigada de 11.4% en 50q y 1.8% en 80q; la frecuencia correcta fue el resultado modal en 100q.",
    },
    xrayCondition: {
      en: "Truncates small-angle rotations and checks whether the correct frequency is merely the most common bitstring (modal outcome), not high per-shot fidelity.",
      es: "Trunca rotaciones pequeñas y evalúa si la frecuencia correcta es la cadena más frecuente (moda), no alta fidelidad por disparo.",
    },
    whyNotGeneral: {
      en: "Approximate QFT alone does not execute controlled modular exponentiation for factoring.",
      es: "Una QFT aproximada aislada no ejecuta exponenciación modular controlada para factorizar.",
    },
  },
  {
    id: "chen2024",
    algorithm: "Phase Estimation",
    authors: "Chen et al.",
    year: 2024,
    preprint: false,
    processor: "IonQ Forte (30q config)",
    headline: {
      en: "30-qubit Phase Estimation at 0.78 distribution fidelity",
      es: "Estimación de fase de 30 cúbits con fidelidad de distribución 0.78",
    },
    technique: {
      en: "Native trapped-ion compilation and plurality voting across equivalent circuit variants",
      es: "Compilación nativa en iones atrapados y votación por pluralidad sobre variantes equivalentes",
    },
    result: {
      en: "Average post-mitigation distribution fidelity of 0.78 at 30 qubits (471 mean compiled 2Q gates).",
      es: "Fidelidad promedio de distribución post-mitigación de 0.78 en 30 cúbits (471 compuertas 2Q promedio).",
    },
    xrayCondition: {
      en: "Uses post-mitigation plurality voting across equivalent variants and a structured unitary far shallower than cryptographic modular arithmetic.",
      es: "Usa votación por pluralidad post-mitigación entre variantes y un operador unitario mucho menos profundo que la aritmética modular.",
    },
    whyNotGeneral: {
      en: "Phase precision on a compact unitary does not reflect controlled modular exponentiation cost.",
      es: "La precisión de fase sobre un unitario compacto no refleja el costo de la exponenciación modular.",
    },
  },
  {
    id: "tranter2025",
    algorithm: "Phase Estimation",
    authors: "Tranter et al.",
    year: 2025,
    preprint: true,
    processor: "56-qubit trapped-ion",
    headline: {
      en: "50 bits of energy precision on a 56-qubit trapped-ion chip",
      es: "50 bits de precisión energética en un chip de iones de 56 cúbits",
    },
    technique: {
      en: "Multi-ancilla phase estimation with classically compiled unitary powers for a 2-qubit H2 system",
      es: "Estimación de fase multi-ancilla con potencias unitarias compiladas clásicamente para H2 de 2 cúbits",
    },
    result: {
      en: "50 bits precision vs. Trotterized reference for H2 (32–36 bits including Trotter error).",
      es: "50 bits de precisión respecto a la referencia Trotterizada de H2 (32–36 bits con error Trotter).",
    },
    xrayCondition: {
      en: "Every controlled power of the 2-qubit molecular Hamiltonian can be classically compiled in advance.",
      es: "Cada potencia controlada del sistema molecular de 2 cúbits se compila clásicamente de antemano.",
    },
    whyNotGeneral: {
      en: "Classical pre-compilation of unitary powers cannot scale to cryptanalytic order finding.",
      es: "Precompilar potencias clásicamente no escala a la búsqueda de orden criptoanalítica.",
    },
  },
  {
    id: "santos2026",
    algorithm: "Shor",
    authors: "dos Santos et al.",
    year: 2026,
    preprint: false,
    processor: "IBM Heron r3 & Nighthawk r1",
    headline: {
      en: "Factoring N = 85, 255, and 771 on IBM processors",
      es: "Factorización de N = 85, 255 y 771 en procesadores IBM",
    },
    technique: {
      en: "Explicit controlled modular multiplications simplified by the structure of Fermat-prime products",
      es: "Multiplicaciones modulares controladas simplificadas por la estructura de productos de primos de Fermat",
    },
    result: {
      en: "Hellinger fidelity up to 0.844 (N=85), 0.946 (N=255), and 0.345–0.592 (N=771).",
      es: "Fidelidad Hellinger hasta 0.844 (N=85), 0.946 (N=255) y 0.345–0.592 (N=771).",
    },
    xrayCondition: {
      en: "Moduli are special Fermat-prime products whose modular arithmetic collapses into bit-shifts and identities.",
      es: "Los módulos son productos especiales de primos de Fermat cuya aritmética modular colapsa a desplazamientos de bits e identidades.",
    },
    whyNotGeneral: {
      en: "Larger N alone does not measure circuit complexity; general RSA composites do not permit bit-shift shortcuts.",
      es: "Un N más grande no mide por sí solo la complejidad; los compuestos RSA generales no admiten estos atajos.",
    },
  },
  {
    id: "abdelrehim2026",
    algorithm: "Shor",
    authors: "Abdel-Rehim",
    year: 2026,
    preprint: false,
    processor: "IBM Heron (156q)",
    headline: {
      en: "73.4% reported factoring success for N = 3,427",
      es: "73.4% de éxito reportado factorizando N = 3,427",
    },
    technique: {
      en: "Classical preselection of the base and multiplicative order, retaining the inverse QFT",
      es: "Preselección clásica de la base y el orden multiplicativo, conservando la QFT inversa",
    },
    result: {
      en: "Reported factoring success of 61.5% for N=205 and 73.4% for N=3,427.",
      es: "Éxito reportado de 61.5% para N=205 y 73.4% para N=3,427.",
    },
    xrayCondition: {
      en: "The multiplicative order r was already known classically before compiling and running the quantum circuit.",
      es: "El orden multiplicativo r ya se conocía clásicamente antes de compilar y ejecutar el circuito cuántico.",
    },
    whyNotGeneral: {
      en: "Knowing the order beforehand already solves the factoring problem classically — mirrors Smolin et al.'s critique.",
      es: "Conocer el orden de antemano ya resuelve la factorización clásicamente — refleja la crítica de Smolin et al.",
    },
  },
  {
    id: "pokharel2024",
    algorithm: "Grover",
    authors: "Pokharel & Lidar",
    year: 2024,
    preprint: false,
    processor: "IBM superconducting",
    headline: {
      en: "5-qubit Grover outperforms classical query baseline",
      es: "Grover de 5 cúbits supera la referencia clásica de consultas",
    },
    technique: {
      en: "Robust dynamical decoupling (DD) and measurement error mitigation",
      es: "Desacoplamiento dinámico robusto (DD) y mitigación de error de medición",
    },
    result: {
      en: "Success above the classical query-model benchmark for complete Grover circuits through 5 qubits.",
      es: "Éxito por encima de la referencia clásica de consultas para circuitos completos de Grover hasta 5 cúbits.",
    },
    xrayCondition: {
      en: "Compares abstract oracle query counts on a 5-qubit toy search space with tailored DD and readout mitigation.",
      es: "Compara consultas abstractas sobre un espacio pequeño de 5 cúbits con DD ajustado y mitigación de lectura.",
    },
    whyNotGeneral: {
      en: "Does not implement a reversible AES or SHA cryptographic oracle or its massive serial gate depth.",
      es: "No implementa un oráculo criptográfico reversible de AES o SHA ni su enorme profundidad serial.",
    },
  },
  {
    id: "tenev2026",
    algorithm: "Grover",
    authors: "Tenev et al.",
    year: 2026,
    preprint: true,
    processor: "IBM Heron r1, r2, and r3",
    headline: {
      en: "~40% raw success on 5-qubit Grover (Heron r3) & 6-qubit recovery",
      es: "~40% de éxito crudo en Grover de 5 cúbits (Heron r3) y recuperación en 6q",
    },
    technique: {
      en: "Topology-aware DD and reducing Grover iteration count below the noiseless optimum",
      es: "DD consciente de la topología y reducción de iteraciones por debajo del óptimo sin ruido",
    },
    result: {
      en: "5q raw success ~35% without DD and ~40% with DD on Heron r3; 6q target recovery with fewer iterations.",
      es: "Éxito crudo en 5q de ~35% sin DD y ~40% con DD en Heron r3; recuperación en 6q con menos iteraciones.",
    },
    xrayCondition: {
      en: "Cuts iteration count short because additional iterations accumulate more noise than amplitude gain; uses newer Heron r3 hardware.",
      es: "Recorta iteraciones porque cada iteración adicional añade más ruido que ganancia; usa hardware más reciente (Heron r3).",
    },
    whyNotGeneral: {
      en: "Circuit- and device-specific tuning does not translate into reversible symmetric-cipher cryptanalysis.",
      es: "El ajuste específico por chip y circuito no se traduce en criptoanálisis reversible de cifrados simétricos.",
    },
  },
];

/**
 * Table 6: Observed unencoded cloud runs vs. conditional fault-tolerant cryptanalytic estimates.
 */
export const FTQC_ESTIMATES: FtqcEstimate[] = [
  {
    id: "emp-grover",
    kind: "empirical",
    label: { en: "This study: Grover search (4–5q)", es: "Este estudio: búsqueda de Grover (4–5q)" },
    qubitsDisplay: "4–5 unencoded",
    qubitsNumeric: 5,
    qubitType: { en: "Unencoded physical qubits", es: "Cúbits físicos sin corrección" },
    summary: {
      en: "IBM 5q: 517 median 2Q gates, 6.9%–19.3% raw (3.9%–16.7% chance-corrected). Rigetti 4q: 10.4% raw (1.1% chance-corrected).",
      es: "IBM 5q: 517 compuertas 2Q medianas, 6.9%–19.3% crudo (3.9%–16.7% corregido). Rigetti 4q: 10.4% crudo (1.1% corregido).",
    },
    source: "Empirical corpus (2,919 jobs)",
  },
  {
    id: "emp-shor",
    kind: "empirical",
    label: { en: "This study: Shor N=15 (a=2, 7)", es: "Este estudio: Shor N=15 (a=2, 7)" },
    qubitsDisplay: "7–10 unencoded",
    qubitsNumeric: 10,
    qubitType: { en: "Unencoded physical qubits", es: "Cúbits físicos sin corrección" },
    summary: {
      en: "153–1,167 transpiled 2Q gates; −3.6% to +4.4% normalized signal under original campaign protocol.",
      es: "153–1,167 compuertas 2Q transpiladas; señal normalizada de −3.6% a +4.4% bajo el protocolo original.",
    },
    source: "Empirical corpus (209 historical jobs)",
  },
  {
    id: "emp-qft",
    kind: "empirical",
    label: { en: "This study: QFT (SR) / Phase Est.", es: "Este estudio: QFT (SR) / Est. de fase" },
    qubitsDisplay: "8–11 unencoded",
    qubitsNumeric: 11,
    qubitType: { en: "Unencoded physical qubits", es: "Cúbits físicos sin corrección" },
    summary: {
      en: "25.5% IBM (8q) & 9.0% IBM (10q) QFT; 0.44% Rigetti (8q); 27.8% raw / 27.6% chance-corrected Phase Est. (11q).",
      es: "25.5% IBM (8q) y 9.0% IBM (10q) en QFT; 0.44% Rigetti (8q); 27.8% crudo / 27.6% corregido en Est. de fase (11q).",
    },
    source: "Empirical corpus (IBM / Rigetti)",
  },
  {
    id: "ftqc-ecc256",
    kind: "ftqc",
    label: { en: "ECC-256 discrete logarithm", es: "Logaritmo discreto ECC-256" },
    qubitsDisplay: "~20,000 physical (~1,450 logical)",
    qubitsNumeric: 20000,
    qubitType: { en: "Fault-tolerant trapped-ion model", es: "Modelo tolerante a fallos (iones atrapados)" },
    summary: {
      en: "Conditional model: ~26 days runtime, ~63% success probability under assumed trapped-ion error rates.",
      es: "Modelo condicional: ~26 días de ejecución y ~63% de éxito bajo tasas de error asumidas en iones atrapados.",
    },
    source: "Häner et al. (2026, preprint)",
  },
  {
    id: "ftqc-rsa-qldpc",
    kind: "ftqc",
    label: { en: "RSA-2048 factoring (qLDPC)", es: "Factorización RSA-2048 (qLDPC)" },
    qubitsDisplay: "~100,000 physical",
    qubitsNumeric: 100000,
    qubitType: { en: "Fault-tolerant qLDPC model", es: "Modelo qLDPC tolerante a fallos" },
    summary: {
      en: "Pinnacle qLDPC architecture conditional on achieving target error thresholds and logical gate overhead.",
      es: "Arquitectura Pinnacle qLDPC condicionada a alcanzar umbrales de error y sobrecarga lógica proyectados.",
    },
    source: "Webster et al. (2026, preprint)",
  },
  {
    id: "ftqc-rsa-surface",
    kind: "ftqc",
    label: { en: "RSA-2048 factoring (Surface code)", es: "Factorización RSA-2048 (Código de superficie)" },
    qubitsDisplay: "<1,000,000 physical",
    qubitsNumeric: 950000,
    qubitType: { en: "Fault-tolerant surface code model", es: "Modelo de código de superficie tolerante a fallos" },
    summary: {
      en: "Surface code with magic-state distillation projecting <1 week runtime under specified noise assumptions.",
      es: "Código de superficie con destilación de estados mágicos proyectando <1 semana bajo supuestos de ruido.",
    },
    source: "Gidney (2025, preprint)",
  },
];

export const FTQC_MILESTONES = [
  {
    id: "non-clifford",
    title: { en: "Universal non-Clifford logical gates", es: "Compuertas lógicas universales no-Clifford" },
    detail: {
      en: "Error-corrected quantum memory alone is not enough — cryptanalysis requires fault-tolerant T / Toffoli magic-state execution at scale.",
      es: "La memoria cuántica corregida no basta: el criptoanálisis exige compuertas lógicas no-Clifford (T / Toffoli) tolerantes a fallos a escala.",
    },
  },
  {
    id: "decoding-latency",
    title: { en: "Full circuit depth & real-time decoding", es: "Profundidad completa y decodificación en tiempo real" },
    detail: {
      en: "Classical error decoders must keep up continuously across billions of gate cycles without falling behind.",
      es: "Los decodificadores clásicos deben seguir el ritmo sin retraso a lo largo de miles de millones de ciclos.",
    },
  },
  {
    id: "failure-prob",
    title: { en: "End-to-end correlated error rates", es: "Tasas reales de error correlacionado" },
    detail: {
      en: "Resource estimates assume independent low physical errors; correlated crosstalk and cosmic/leakage faults can inflate overhead.",
      es: "Las estimaciones asumen errores físicos independientes; los errores correlacionados y fugas pueden multiplicar el costo.",
    },
  },
  {
    id: "interconnects",
    title: { en: "High-fidelity inter-module links", es: "Enlaces de alta fidelidad entre módulos" },
    detail: {
      en: "Scaling from hundreds to tens of thousands of qubits requires fast, low-error couplers or optical links across chips.",
      es: "Escalar de cientos a decenas de miles de cúbits exige acopladores o enlaces ópticos rápidos y de bajo error entre chips.",
    },
  },
];
