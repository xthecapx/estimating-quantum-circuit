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
    reference: 40,
    url: "https://doi.org/10.1103/PhysRevLett.133.150602",
    processor: { en: "IBM superconducting processor", es: "Procesador superconductor de IBM" },
    question: {
      en: "How did measuring early help a Fourier transform reach 37 qubits?",
      es: "¿Cómo ayudó medir antes a llegar a 37 cúbits en la transformada de Fourier?",
    },
    result: {
      en: "The team certified that process fidelity exceeded 50% at 16 qubits and 1% at 37 qubits. This measures how closely the operation matches the ideal transform.",
      es: "El equipo certificó una fidelidad de proceso superior al 50 % en 16 cúbits y al 1 % en 37. Esta medida indica cuánto se parece la operación a la transformación ideal.",
    },
    technique: {
      en: "A classical computer used each measurement to adjust later operations (feedforward). This replaced many two-qubit gates. Pulses protected idle qubits during the wait (dynamical decoupling, or DD).",
      es: "Un computador clásico usó cada medición para ajustar operaciones posteriores y sustituyó muchas compuertas de dos cúbits. Una serie de pulsos protegió los cúbits inactivos durante la espera (desacoplamiento dinámico o DD).",
    },
    meaning: {
      en: "This works when the quantum Fourier transform (QFT) ends in a measurement. Our test needed the quantum output intact to run the inverse transform.",
      es: "El método funciona cuando la transformada cuántica de Fourier (QFT) termina en una medición. Nuestra prueba necesitaba conservar la salida cuántica para aplicar la transformada inversa.",
    },
  },
  {
    id: "aumann2026",
    algorithm: "QFT",
    authors: "Aumann et al.",
    year: 2026,
    preprint: true,
    reference: 41,
    url: "https://arxiv.org/abs/2604.12465v3",
    processor: { en: "IBM Heron r3 · Rigetti Ankaa-3", es: "IBM Heron r3 · Rigetti Ankaa-3" },
    question: {
      en: "How could a 52-qubit result be nearly perfect after voting?",
      es: "¿Cómo se logró un resultado casi perfecto con 52 cúbits tras una votación?",
    },
    result: {
      en: "On IBM, process fidelity was about 1% at 50 qubits. After voting, the team got the right answer almost every time through 52 qubits.",
      es: "En IBM la fidelidad de proceso fue de cerca del 1 % en 50 cúbits. Tras la votación, el equipo obtuvo la respuesta correcta casi siempre hasta los 52 cúbits.",
    },
    technique: {
      en: "The team combined Parity Twine synthesis, gates native to the chip and dynamical decoupling (DD). A vote picked the most common answer across 21 circuit variants.",
      es: "El equipo combinó la técnica Parity Twine, compuertas nativas del chip y desacoplamiento dinámico (DD). Una votación eligió la respuesta más frecuente entre 21 variantes del circuito.",
    },
    meaning: {
      en: "The vote measures how well a group of runs identifies an answer. Process fidelity measures the quality of the quantum operation itself.",
      es: "La votación mide qué tan bien identifica una respuesta el conjunto de ejecuciones. La fidelidad de proceso evalúa la operación cuántica en sí.",
    },
  },
  {
    id: "coote2026",
    algorithm: "QFT",
    authors: "Coote et al.",
    year: 2026,
    preprint: true,
    reference: 42,
    url: "https://arxiv.org/abs/2608.05435",
    processor: { en: "IBM Heron r3 (ibm_boston)", es: "IBM Heron r3 (ibm_boston)" },
    question: {
      en: "What did finding the right frequency at 100 qubits mean?",
      es: "¿Qué significó hallar la frecuencia correcta con 100 cúbits?",
    },
    result: {
      en: "At 100 qubits the correct frequency appeared more often than any other single answer. With readout errors mitigated, estimated process fidelity was 11.4% at 50 qubits and 1.8% at 80.",
      es: "En 100 cúbits la frecuencia correcta apareció más veces que cualquier otra respuesta individual. Tras mitigar errores de lectura, la fidelidad de proceso estimada fue del 11,4 % en 50 cúbits y del 1,8 % en 80.",
    },
    technique: {
      en: "The team shortened the QFT by using neighboring qubits and skipping small rotations. They also chose where to place each qubit and used dynamical decoupling (DD) to reduce noise.",
      es: "El equipo acortó la QFT usando cúbits vecinos y omitiendo rotaciones pequeñas. También eligió la ubicación de cada cúbit y aplicó desacoplamiento dinámico (DD) para reducir el ruido.",
    },
    meaning: {
      en: "The most frequent answer can still be rare. We would need its share of all shots to know how likely a single run was to succeed.",
      es: "Incluso la respuesta más frecuente puede ser poco común. Para conocer la probabilidad de acertar en un intento haría falta saber qué fracción de las mediciones dio esa respuesta.",
    },
  },
  {
    id: "chen2024",
    algorithm: "Phase Estimation",
    authors: "Chen et al.",
    year: 2024,
    preprint: false,
    reference: 43,
    url: "https://doi.org/10.22331/q-2024-11-07-1516",
    processor: { en: "IonQ Forte (30 qubits)", es: "IonQ Forte (30 cúbits)" },
    question: {
      en: "What does a fidelity of 0.78 mean at 30 qubits?",
      es: "¿Qué significa una fidelidad de 0,78 en 30 cúbits?",
    },
    result: {
      en: "After error mitigation, the measured distribution of answers had an average fidelity of 0.78 to the ideal distribution. The compiled circuits averaged 471 two-qubit gates.",
      es: "Tras mitigar errores, la distribución de respuestas tuvo una fidelidad media de 0,78 respecto a la distribución ideal. Los circuitos compilados usaron en promedio 471 compuertas de dos cúbits.",
    },
    technique: {
      en: "The team compiled equivalent versions for a trapped-ion processor and combined their answers by voting.",
      es: "El equipo compiló versiones equivalentes para un procesador de iones atrapados y combinó sus respuestas por votación.",
    },
    meaning: {
      en: "The score compares two distributions. Reading it as a 78% chance of recovering an order in Shor’s algorithm would mix up two different tests.",
      es: "La cifra compara dos distribuciones. Interpretarla como un 78 % de probabilidad de recuperar el orden en Shor mezclaría dos pruebas distintas.",
    },
  },
  {
    id: "tranter2025",
    algorithm: "Phase Estimation",
    authors: "Tranter et al.",
    year: 2025,
    preprint: true,
    reference: 44,
    url: "https://arxiv.org/abs/2506.17207",
    processor: { en: "56-qubit trapped-ion processor", es: "Procesador de iones atrapados de 56 cúbits" },
    question: {
      en: "How did a two-qubit molecule model yield 50 bits of precision?",
      es: "¿Cómo dio un modelo molecular de dos cúbits 50 bits de precisión?",
    },
    result: {
      en: "The energy estimate for hydrogen matched a simplified reference to 50 bits. Including the approximation error in that reference (Trotter error) left 32–36 bits.",
      es: "La energía estimada del hidrógeno coincidió en 50 bits con una referencia simplificada. Al incluir el error de esa aproximación (error de Trotter), quedaron entre 32 y 36 bits.",
    },
    technique: {
      en: "The H₂ model was small enough for a classical computer to prepare each controlled operation in advance. Extra qubits recorded the phase with high precision.",
      es: "El modelo de H₂ era tan pequeño que un computador clásico podía preparar cada operación controlada de antemano. Los cúbits auxiliares registraron la fase con alta precisión.",
    },
    meaning: {
      en: "As in Chapter 3, adding counting qubits improves resolution. The difficult part for factoring is carrying out the arithmetic on a large work register.",
      es: "Como en el capítulo 3, añadir cúbits de conteo mejora la resolución. Al factorizar, la dificultad está en ejecutar la aritmética sobre un registro de trabajo grande.",
    },
  },
  {
    id: "santos2026",
    algorithm: "Shor",
    authors: "dos Santos et al.",
    year: 2026,
    preprint: false,
    reference: 45,
    url: "https://doi.org/10.1038/s41598-026-69823-6",
    processor: { en: "IBM Heron r3 · Nighthawk r1", es: "IBM Heron r3 · Nighthawk r1" },
    question: {
      en: "What made 85, 255 and 771 easier to factor?",
      es: "¿Qué facilitó la factorización de 85, 255 y 771?",
    },
    result: {
      en: "The team compared measured and ideal distributions using Hellinger fidelity. It reached 0.844 for 85 and 0.946 for 255, and ranged from 0.345 to 0.592 for 771.",
      es: "El equipo comparó las distribuciones medidas e ideales con la fidelidad de Hellinger. Alcanzó 0,844 para 85 y 0,946 para 255, y osciló entre 0,345 y 0,592 para 771.",
    },
    technique: {
      en: "These numbers are products of Fermat primes. For the chosen inputs, some modular multiplications reduced to shifting bits or leaving them unchanged.",
      es: "Estos números son productos de primos de Fermat. Para las entradas elegidas, algunas multiplicaciones modulares se redujeron a desplazar bits o dejarlos intactos.",
    },
    meaning: {
      en: "A larger number can still have a short circuit. An arbitrary RSA modulus offers no guarantee of the same shortcuts.",
      es: "Un número mayor puede tener un circuito corto. Un módulo RSA arbitrario no garantiza los mismos atajos.",
    },
  },
  {
    id: "abdelrehim2026",
    algorithm: "Shor",
    authors: "Abdel-Rehim",
    year: 2026,
    preprint: false,
    reference: 46,
    url: "https://doi.org/10.1109/IICC69623.2026.11582691",
    processor: { en: "IBM Heron (156 qubits)", es: "IBM Heron (156 cúbits)" },
    question: {
      en: "What was already known before factoring 3,427?",
      es: "¿Qué se sabía de antemano al factorizar 3427?",
    },
    result: {
      en: "The study reported factoring success of 61.5% for 205 and 73.4% for 3,427.",
      es: "El estudio informó un éxito de factorización del 61,5 % para 205 y del 73,4 % para 3427.",
    },
    technique: {
      en: "The researcher chose the base and calculated its order on a classical computer before running the quantum circuit. The circuit still included the inverse QFT.",
      es: "El investigador eligió la base y calculó su orden en un computador clásico antes de ejecutar el circuito cuántico. El circuito conservó la QFT inversa.",
    },
    meaning: {
      en: "Recall the repeating cycle in Chapter 3. Its length is the order. Finding that unknown length is the very task Shor assigns to the quantum computer.",
      es: "Recuerda el ciclo del capítulo 3. Su longitud es el orden. Descubrir esa longitud desconocida es precisamente la tarea que Shor asigna al computador cuántico.",
    },
  },
  {
    id: "pokharel2024",
    algorithm: "Grover",
    authors: "Pokharel & Lidar",
    year: 2024,
    preprint: false,
    reference: 47,
    url: "https://doi.org/10.1038/s41534-023-00794-6",
    processor: { en: "IBM superconducting processor", es: "Procesador superconductor de IBM" },
    question: {
      en: "Which classical benchmark did five-qubit search beat?",
      es: "¿Qué referencia clásica superó la búsqueda con cinco cúbits?",
    },
    result: {
      en: "Through five qubits, complete Grover circuits beat the classical success benchmark for a given number of queries to a function that checks an answer.",
      es: "Hasta cinco cúbits, los circuitos completos de Grover superaron el éxito clásico para una cantidad dada de consultas a una función que verifica la respuesta.",
    },
    technique: {
      en: "The team applied pulses to protect idle qubits (dynamical decoupling, or DD) and mitigated errors when reading the result.",
      es: "El equipo aplicó pulsos para proteger los cúbits inactivos (desacoplamiento dinámico o DD) y mitigó errores al leer el resultado.",
    },
    meaning: {
      en: "Counting queries leaves out the cost of each check. For AES, a single check would need a reversible version of the cipher.",
      es: "Contar consultas deja fuera el costo de cada verificación. En AES, una sola verificación exigiría una versión reversible del cifrado.",
    },
  },
  {
    id: "tenev2026",
    algorithm: "Grover",
    authors: "Tenev et al.",
    year: 2026,
    preprint: true,
    reference: 48,
    url: "https://arxiv.org/abs/2604.23228",
    processor: { en: "IBM Heron r1, r2, r3", es: "IBM Heron r1, r2, r3" },
    question: {
      en: "Why did fewer Grover iterations help at six qubits?",
      es: "¿Por qué ayudó usar menos iteraciones de Grover en seis cúbits?",
    },
    result: {
      en: "At six qubits, fewer iterations recovered the target. At five qubits on Heron r3, raw success was about 35% without dynamical decoupling (DD) and 40% with it.",
      es: "Con seis cúbits y menos iteraciones se recuperó el objetivo. Con cinco cúbits en Heron r3 el éxito observado fue de alrededor del 35 % sin desacoplamiento dinámico (DD) y del 40 % con él.",
    },
    technique: {
      en: "The team tailored DD to the chip’s connections and stopped earlier than the ideal, noise-free algorithm would.",
      es: "El equipo ajustó el DD a las conexiones del chip y detuvo la búsqueda antes de lo que indicaría el algoritmo ideal sin ruido.",
    },
    meaning: {
      en: "Each extra round can amplify the right answer but also adds noise. The best stopping point depends on both the circuit and the device.",
      es: "Cada ronda puede reforzar la respuesta correcta y también añade ruido. El mejor momento para detenerse depende tanto del circuito como del dispositivo.",
    },
  },
];

/**
 * Table 6: Observed unencoded cloud runs vs. conditional fault-tolerant cryptanalytic estimates.
 */
export const FTQC_ESTIMATES: FtqcEstimate[] = [
  {
    id: "emp-qft",
    kind: "empirical",
    label: { en: "QFT / phase estimation", es: "QFT / estimación de fase" },
    min: 8,
    max: 11,
    chapter: 2,
    summary: {
      en: "Round-trip QFT success on IBM fell from 25.5% at 8 qubits to 9.0% at 10. Rigetti recorded 0.44% at 8 qubits. At 11 qubits, phase estimation reached 27.8% before and 27.6% after correcting for chance.",
      es: "En la QFT de ida y vuelta, el éxito en IBM bajó del 25,5 % en 8 cúbits al 9,0 % en 10. Rigetti registró un 0,44 % en 8 cúbits. En 11 cúbits la estimación de fase alcanzó un 27,8 % antes de corregir por azar y un 27,6 % después.",
    },
    interpretation: {
      en: "Our QFT test had to undo the transform and recover the input. That extra step matters when comparing it with the 37-qubit experiment in Table 5.",
      es: "Nuestra prueba de QFT debía invertir la transformación y recuperar la entrada. Ese paso adicional importa al compararla con el experimento de 37 cúbits de la tabla 5.",
    },
  },
  {
    id: "emp-shor",
    kind: "empirical",
    label: { en: "Shor · N = 15", es: "Shor · N = 15" },
    min: 7,
    max: 10,
    chapter: 3,
    summary: {
      en: "For bases 2 and 7 the compiled circuits used 153–1,167 two-qubit gates. Under the original settings the normalized signal ranged from −3.6% to +4.4%.",
      es: "Para las bases 2 y 7, los circuitos compilados usaron entre 153 y 1167 compuertas de dos cúbits. Con los ajustes originales la señal normalizada fue del −3,6 % al +4,4 %.",
    },
    interpretation: {
      en: "Zero is the guessing baseline from Chapter 3. Even for the same number, 15, changing the base changed how much work the processor had to do.",
      es: "El cero corresponde al azar del capítulo 3. Incluso con el mismo número, 15, cambiar la base alteró la cantidad de trabajo del procesador.",
    },
  },
  {
    id: "emp-grover",
    kind: "empirical",
    label: { en: "Grover search", es: "Búsqueda de Grover" },
    min: 4,
    max: 5,
    chapter: 2,
    summary: {
      en: "At 5 qubits on IBM, raw success ranged from 6.9% to 19.3% (3.9%–16.7% after correcting for chance). At 4 qubits on Rigetti, it was 10.4% (1.1% after correction).",
      es: "En 5 cúbits de IBM el éxito fue del 6,9 % al 19,3 % (del 3,9 % al 16,7 % tras corregir por azar). En 4 cúbits de Rigetti fue del 10,4 % (1,1 % tras la corrección).",
    },
    interpretation: {
      en: "IBM recorded a median of 517 two-qubit gates after compilation. Rigetti counted up to 84 at submission. These counts describe different stages.",
      es: "IBM registró una mediana de 517 compuertas de dos cúbits tras la compilación. En Rigetti se contaron hasta 84 al enviar el circuito. Son etapas distintas.",
    },
  },
  {
    id: "ftqc-ecc256",
    kind: "ftqc",
    target: "ECC-256",
    label: { en: "ECC-256 · trapped ions", es: "ECC-256 · iones atrapados" },
    count: 20000,
    qualifier: "approximate",
    summary: {
      en: "The model uses about 20,000 physical qubits to support about 1,450 logical qubits. It estimates a 63% chance of solving the elliptic curve discrete logarithm in about 26 days.",
      es: "El modelo usa unos 20.000 cúbits físicos para mantener unos 1450 cúbits lógicos. Estima una probabilidad del 63 % de resolver el logaritmo discreto de la curva elíptica en unos 26 días.",
    },
    interpretation: {
      en: "Those 26 days assume the machine already exists and meets the model’s error rates. They describe the duration of one calculation.",
      es: "Esos 26 días suponen que la máquina ya existe y cumple las tasas de error del modelo. Describen la duración de un cálculo.",
    },
    source: "[59] Häner et al. (2026)",
    url: "https://arxiv.org/abs/2609.05625",
  },
  {
    id: "ftqc-rsa-qldpc",
    kind: "ftqc",
    target: "RSA-2048",
    label: { en: "RSA-2048 · qLDPC", es: "RSA-2048 · qLDPC" },
    count: 100000,
    qualifier: "approximate",
    summary: {
      en: "The Pinnacle design estimates about 100,000 physical qubits to factor an RSA-2048 modulus. It uses a quantum low-density parity-check code (qLDPC) to protect the calculation.",
      es: "El diseño Pinnacle estima unos 100.000 cúbits físicos para factorizar un módulo RSA de 2048 bits. Protege el cálculo con un código cuántico de verificación de paridad de baja densidad (qLDPC).",
    },
    interpretation: {
      en: "Both RSA rows aim to factor the same size of number. This design uses a different error-correction method and assumes the hardware meets its error thresholds.",
      es: "Las dos filas de RSA buscan factorizar números del mismo tamaño. Este diseño usa otro método de corrección y supone que el equipo cumple sus umbrales de error.",
    },
    source: "[58] Webster et al. (2026)",
    url: "https://arxiv.org/abs/2602.11457",
  },
  {
    id: "ftqc-rsa-surface",
    kind: "ftqc",
    target: "RSA-2048",
    label: { en: "RSA-2048 · surface code", es: "RSA-2048 · código de superficie" },
    count: 1000000,
    qualifier: "upperBound",
    summary: {
      en: "This model estimates that a machine using a surface code and magic-state distillation could factor an RSA-2048 modulus in less than a week with fewer than one million physical qubits.",
      es: "El modelo estima que una máquina con código de superficie y destilación de estados mágicos podría factorizar un módulo RSA de 2048 bits en menos de una semana con menos de un millón de cúbits físicos.",
    },
    interpretation: {
      en: "One million is an upper bound. The paper gives no exact count here, so the two RSA rows cannot establish a precise ratio.",
      es: "Un millón es un límite superior. Sin una cifra exacta, las dos filas de RSA no permiten calcular una proporción precisa.",
    },
    source: "[57] Gidney (2025)",
    url: "https://arxiv.org/abs/2505.15917",
  },
];

export const FTQC_MILESTONES = [
  {
    title: { en: "Logical gates", es: "Compuertas lógicas" },
    detail: {
      en: "Can the machine perform all necessary operations, including non-Clifford gates, while correcting errors?",
      es: "¿Puede realizar todas las operaciones necesarias, incluidas las compuertas no Clifford, mientras corrige errores?",
    },
  },
  {
    title: { en: "Circuit depth", es: "Profundidad del circuito" },
    detail: {
      en: "Can a classical decoder keep up with every error check until the full calculation finishes?",
      es: "¿Puede el decodificador clásico seguir el ritmo de las comprobaciones de errores hasta terminar el cálculo?",
    },
  },
  {
    title: { en: "Overall reliability", es: "Fiabilidad del cálculo" },
    detail: {
      en: "How often does the entire calculation succeed when several qubits suffer errors together?",
      es: "¿Con qué frecuencia se completa el cálculo con éxito cuando varios cúbits sufren errores a la vez?",
    },
  },
  {
    title: { en: "Connections", es: "Conexiones" },
    detail: {
      en: "How much time and accuracy does the machine lose when it moves information between modules?",
      es: "¿Cuánto tiempo y precisión se pierden al transferir información entre módulos?",
    },
  },
];
