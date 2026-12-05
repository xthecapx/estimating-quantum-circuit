Title,Authors,URL,DOI,Published Date,Summary
Cybersecurity in an era with quantum computers: will we be ready?,,https://eprint.iacr.org/2015/1075.pdf,,,"## Cybersecurity in an era with quantum computers: will we be ready?

#### Michele Mosca∗

Institute for Quantum Computing and Department of Combinatorics and Optimization, University of Waterloo, Waterloo, Ontario , Canada

Perimeter Institute for Theoretical Physics, Waterloo, Ontario, Canada

Canadian Institute for Advanced Research, Toronto, Ontario, Canada

### 1 The Problem

Cyber technologies are becoming an increasingly important part of all facets of our lives. Consequently, 
cybersecurity is a fundamental and growing part of what it means for us to be safe. One of the most 
fundamental pillars of cybersecurity is cryptography. Most of the cryptography tools we use today rely 
on computational assumptions, such as the hardness of factoring 2048 bit numbers. These computational 
problems are sometimes broken (e.g. [Tut00], [BFMV84], [FMS01], [WY05]) by algorithmic advances or 
increased computing power. 
Two decades ago, we learned that the quantum paradigm implies that essentially all the deployed public 
key cryptography will be completely broken by a quantum computer [Sho94] and that brute force attacks of 
symmetric ciphers can also be sped up by roughly a quadratic factor [Gro96, BBHT98]. 
Most new paradigms are not initially greeted with great acceptance, as described nicely in the Max 
Planck quote [Kuh70]: “A new scientific truth does not triumph by convincing its opponents and making 
them see the light, but rather because its opponents eventually die, and a new generation grows up that is 
familiar with it.” There has been much skepticism about the prospect of a large scale quantum computer 
in the forseeable future (or ever) capable of implementing Shor’s algorithms or quantum searching. People 
naturally ask if they can continue to delay taking action, since there are many other urgent and serious 
matters at hand. Whether one can continue to delay roughly depends on three questions. 
• Firstly, how long do you need your cryptographic keys to be remain secure? Denote this number by x, the security shelf-life. We may have x = 0 years for applications requiring only real-time security. Or maybe x = 10, 20, 100 years when protecting your personal health information, trade secrets, or national security information. The value of x is in general a personal or business or policy decision. 
• Next, how long will it take to deploy a set of tools that are quantum-safe? Denote this number by y, the migration time. For example, we may have y = 0 years if this is simply a matter of deploying an auto-update that replaces AES-128 with AES-256 within a system fully controlled by a single vendor. However, we may have y ≥ 15 years if it involves a relatively untested public-key encryption method that has to be adapted for a constrained environment with many players who must agree on a standard. 
• Lastly, how long will it be before a quantum computer, or some other method, breaks the currently deployed public-key cryptography tools? Let z denote this number, the collapse time. 

If x + y > z, we have a serious problem today [Mos13] , since information protected by quantum vulnerable tools at the end of the next y years can be broken by quantum attacks in less than x years from then. So what is z? In 2011, colleagues at IBM [SDCTK11] stated “Rapid improvements in experimental quantum hardware suggest that a threshold for the design and the construction of fault-tolerant systems may be reached in the next five years”. Colleagues at Yale [DS13] nicely laid out seven stages to building a large-scale quantum computer, and report that several implementations, including superconducting qubits, have reached stage 3 and are working on stage 4. Impressive developments toward reaching stage 4 continue ∗mmosca@uwaterloo.ca Supported by NSERC, CIFAR, ORF, CFI and ONR. IQC and Perimeter Institute are supported in part by the Government of Canada and the Province of Ontario.

worldwide (e.g. [CMS+15] [RPH+15] [KBF+15]). The last 3 stages will involve an intense focused engi 
neering effort to scale fault-tolerant designs of quantum computing systems. While it is hard to predict how 
long these final stages will take, there is no reason for cybersecurity experts to be confident that it will take 
much more than a decade or so. 1 
At present, as I also stated at NIST earlier this year [NIST15], I estimate a 1/7 chance of breaking 
RSA-2048 by 2026 and a 1/2 chance by 2031. 
This estimate roughly follows from projections of some key values, such as: 
• When will we reach the design of a fault-tolerant scalable qubit? For example, IARPA [IARPA15] have recently issued a broad agency announcement for proposals to build “a logical qubit from a number of imperfect physical qubits by combining high-fidelity multi-qubit operations with extensible integration” with a target end date in 2021. 
• How many physical qubits will we need to break RSA-2048? This depends on a number of issues, including the efficiency of fault-tolerant error correcting codes, the physical error models and error rates of the physical quantum computer, optimizations in quantum factoring algorithms, and the efficiency of the synthesis of factoring algorithms into fault-tolerant gates. Current estimates range from tens of millions to a billion physical qubits. 
• How long will it take to scale the scalable design to the size sufficient to break RSA-2048? At some point, we can expect some sort of Moore’s Law scaling, with new tools and methods to allow further scaling being developed in a manner similar to what has happened with conventional computing technologies. However, before we reach this point, the rate of scaling may be hard to predict. Some of the required tools will already be available thanks to decades of scaling of conventional computing technologies. And some of the required tools are being developed in anticipation of the need to scale. 

On a related note, very recently, the NSA has announced preliminary plans for transitioning to quantum resistant algorithms [NSA15].

### 2 The solutions

There are two complementary families of possible solutions. 
One family of solutions is sometimes known as post-quantum cryptography, and refers to conventional 
ciphers based on mathematical problems other than factoring and discrete logarithms, and that we believe are 
secure against quantum attack. These solutions have the convenience of working on conventional hardware. 
With these solutions we are still in the situation of computational security based on the hypothesized hardness 
of some problem. 
Another family of solutions is known as quantum cryptography. A downside is that one needs a quantum 
channel – a means for sending quantum bits between locations. While in the short term, such quantum 
channels are available from point to point over relatively short distances, in the medium and long term 
satellite quantum communication and quantum repeaters will enable global distance QKD. A big advantage 
is that there are no computational assumptions. 
It is very important to emphasize that the cryptographic ecosystem is strongest if and when both families 
of solutions are available. For example, some users will benefit from “good enough” security at lower cost, 
while others will appreciate a highly reliable method for providing long-term confidentiality. Furthermore, 
together they can achieve security tools with useful properties that can cannot be achieved by either family 
of solutions on its own. For example [IM12], one can use post-quantum signatures based on hash-functions 
together with QKD-based key establishment in order to obtain, in a public-key setting, cryptographic keys 

1It is important, for the purposes of dealing with the quantum threat to cybersecurity, to distinguish progress along this well-defined roadmap to a full-fledged large-scale quantum computer, from other research results that have been announced over the years. Once we reach stage 7 in the Devoret-Schoelkopf stages of building a fault-tolerant quantum computer, it will be valuable to ask the question “How big of a number has been factored?”, or “How many logical qubits do you have?”. Until then, these are not the right benchmarks for people concerned about quantum cryptanalysis. We should be asking about achieving the benchmarks needed for a scalable fault-tolerant quantum computer. Large-scale factorizations will be implemented on logical qubits composed of many physical qubits. In contrast, several proof of concept implementations of quantum factorization reported to date were implemented at the physical system level. Such experiments at best indirectly demonstrate some degree of control relevant to stages 1, 2 and 3, however, in most cases, these have been done in systems where there are no clear plans to achieve stages 4 through 7. Other implementations are even less relevant to gauging progress towards quantum factorization of large numbers (e.g. as discussed in [SSV13]). Furthermore it is also worth distinguishing between experimental efforts aiming to achieve full-fledged large-scale quantum computation, which is known to be a threat to cryptography, from other efforts that may aim to capture some of the computa tional power of quantum physics, but that essentially bypass the critical step of achieving a fault-tolerant scalable design that can implement Shor’s algorithm.

that are cryptographically unbreakable provided that the hash-function used is not broken at the time the key is established. The only known way to achieve this with only conventional cryptography, without adding additional assumptions (like bounded memory assumptions), is to use public-key encryption to establish the keys. In this case, for the keys to remain secure, the public-key encryption must not be broken. Complexity theory gives us much greater confidence in the short-term security of a hash function than in the long-term security of a public-key encryption scheme (which requires more mathematical structure). While in principle we have solutions, how ready are we to quantum-proof in practice? What is y, the migration time? Can we do this quickly or will it take decades?

### 3 Next steps

A wide range of research, ranging from fundamental to applied, still needs to be done to take QKD from 
its current state to one where it is a widely deployed global solution that can be reliably certified and be 
a part of major standards. In the short term, it is a feasible point-to-point and trusted repeater solution 
that organizations may take advantage of (in addition to the best available conventional cryptography) in 
order to have the most secure quantum-safe cryptography solutions available today. While this potential 
market may be relatively small at present, it will grow immensely once satellite QKD and untrusted quantum 
repeaters are widely deployed. It is important that we design the next-generation cryptography standards 
to be compatible with these solutions. 
Post-quantum cryptography also requires a wide range of research from fundamental studies of their 
resistance to quantum attacks, to studies of their efficiencies under various resources constraints, to studies 
of their side-channel resistance. 
Practical deployments of both quantum and post-quantum cryptography sooner rather than later will 
enable the applied cryptography and security community to battle-test these solutions under real-world 
conditions and better prepare them for “show-time” when the current cryptography tools are no longer able 
to provide the required security. 
Appropriate standards and practices will need to be in place, and it has been encouraging to see major 
standards organizations such as ETSI, NIST, NICT, and IETF involved in the quantum-safe cryptography 
space for a number of years. 
We will also need a new generation of cryptographers who understand how conventional cryptography 
works, who understand the landscape of the quantum-safe cryptography options, and who understand how 
to take new cryptography tools into practical applications. 
We are still many years away from the widespread deployment of reliable quantum-safe cryptography. 
There is no quick fix and we cannot quickly make up lost time. While a large-scale quantum computer is a 
medium-term threat, given the wide and deep range of work to be done in order to widely deploy quantum 
safe cryptography in practice, it is unfortunately not clear that y < z, that the migration time is less than 
the collapse time. 
Despite the many technical and scientific challenges to deploying quantum-safe cryptography, the main 
challenges in my opinion are the business and policy decisions that would drive the adoption of quantum-safe 
cryptography. If we have an opportunity to inform and influence such decisions, this would be very helpful. 
For example, one can ask people and organizations to articulate their plan for managing the risk associated 
with the quantum threat. 
Harnessing the power of quantum mechanics in large-scale quantum computers will allow us to solve many 
valuable problems for humanity, but we must first take the catastrophic impact of breaking cybersecurity off 
the table by developing and deploying a suite a quantum-safe cryptographic tools before quantum computers 
arrive. 
Quantum-safe cryptography is a necessary part of cybersecurity in an era with quantum computers. 
There are many important and difficult research challenges we need to tackle so that we may be ready. 

### References

[BBHT98] Michel Boyer, Gilles Brassard, Peter Høyer, Alain Tapp, “Tight bounds on quantum searching,” 
Fortschritte der Physik 56(5-5) (1998), 493-505. 
[BFMV84] I. F. Blake, R. Fuji-Hara, R. C. Mullin, S. A. Vanstone, “Computing logarithms in finite fields 
of characteristic two”, SIAM J. Algebraic Discrete Methods 5 (2), 276285, 1984. 
[CMS+15] A. D. C´orcoles , E. Magesan, S. J. Srinivasan, A. W. Cross, M. Steffen, J. M. Gambetta, and J. M. 
Chow. “Demonstration of a quantum error detection code using a square lattice of four superconducting 
qubits.” Nature Communications 6, 2015. 

[DS13] M. Devoret and R. J. Schoelkopf, “Superconducting circuits for quantum information: an outlook”, 
Science, 339, no. 6124, 1169-1174, 2013. 
[FMS01] S. R. Fluhrer, I. Mantin and A. Shamir, “Weaknesses in the Key Scheduling Algorithm of RC4”, 
In Selected Areas in Cryptography 2001, Springer, 1 24, 2001. 
[Gro96] L. Grover, “A fast quantum mechanical algorithm for database search” Proceedings of the 28th 
Annual ACM Symposium on the Theory of Computing (STOC 1996), 212-219, 1996. 
[IARPA15] http://www.iarpa.gov/index.php/research-programs/logiq 
[IM12] L. Ioannou, M. Mosca, “A new spin on Quantum Cryptography: Avoiding trapdoors and embrac 
ing public keys”, In Proceedings of the 4th International Conference on Post-Quantum Cryptography 
(PQCrypto 2011), Lecture Notes in Computer Science, Vol. 7071, 255-274, Springer, 2011. 
[KBF+15] J. Kelly, R. Barends, A. G. Fowler, A. Megrant, E. Jeffrey, T. C. White, D. Sank, H. Wang, J. 
Wenner, M. Steffen, A. N. Cleland and J. M. Martinis, “State preservation by repetitive error detection 
in a superconducting quantum circuit.” Nature 519, no. 7541, 66-69, 2015. 
[Kuh70] Thomas Kuhn, “The Structure of Scientific Revolutions”, p. 150, 1970. 

[Mos13] M. Mosca, “Setting the Scene for the ETSI Quantum-safe Cryptography Workshop”, e-proceedings of 1st Quantum-Safe-Crypto Workshop, Sophia Antipolis, 26-27 September 2013.

[NIST15] NIST Workshop on Cybersecurity in a Post-Quantum World, April 2015. http://nist.gov/itl/csd/ct/post-quantum-crypto-workshop-2015.cfm

[NSA15] NSA Information Assurance web page. https://www.nsa.gov/ia/programs/suiteb cryptography/index.shtml, accessed Aug. 2015.

[RPH+15] D. Rist`e, S. Poletto, M-Z. Huang, A. Bruno, V. Vesterinen, O-P. Saira, and L. DiCarlo. “Detecting bit-flip errors in a logical qubit using stabilizer measurements.” Nature Communications 6, 2015.

[Sho94] Peter Shor, “Algorithms for Quantum Computation: Discrete Logarithms and Factoring,” Proceed ings of the 35th Annual Symposium on Foundations of Computer Science (1994), 124-134.

[SSV13] John A. Smolin, Graeme Smith, and Alexander Vargo “Oversimplifying quantum factoring”, Nature, Vol. 499, Number 7457, (2013) 163–165.

[SDCTK11] M. Steffen, D. P. DiVincenzo, J. M. Chow, T. N. Theis, and M. B. Ketchen, “Quantum com puting: An IBM perspective.”, IBM Journal of Research and Development 55, no. 5, paper 13, 2011.

[Tut00] W. T. Tutte, “Fish and I”. Springer Berlin Heidelberg, 2000. 
[WY05] X. Wang and H. Yu. “How to break MD5 and other hash functions.” In Advances in Cryptology - 
EUROCRYPT 2005, Springer, 19-35, 2005. 

"
An Updated Methodology for Quantum Risk Assess,,https://globalriskinstitute.org/mp-files/pdf-an-updated-methodology-for-quantum-risk-assessment.pdf/,,,"SEPTEMBER 2025

## AN UPDATED METHODOLOGY FOR QUANTUM RISK ASSESSMENT

Authors Dr. Michele Mosca, CEO and co-founder, evolutionQ John Mulholland, Director, Quantum Risk Management, evolutionQ

### An Updated Methodology for Quantum Risk Assessment

Dr. Michele Mosca, John Mulholland

August 2025

Introduction 
In 2017, when “A Methodology for Quantum Risk Assessment” 1 was published, the issues 
related to the quantum threat were not widely understood or appreciated within the 
cybersecurity community. For many, the requisite development of mature quantum 
computers was uncertain, or at least too far in the future to be an immediate concern. 
Others had not considered the combination of factors that could make sensitive data 
vulnerable to exploitation well in advance of the emergence of a Cryptographically Relevant 
Quantum Computer (CRQC). 
One major goal of the original Quantum Risk Assessment (QRA) process was to address 
these issues by increasing awareness of the quantum threat and of the time required by 
most organizations to address it. 
Since the publication of the original paper, dozens of assessments have been conducted 
using this methodology with organizations in a variety of industries in many parts of the 
world. Adapting the methodology to organizations of different size, geographic distribution 
and technological makeup have caused it to evolve in several important aspects. But the 
most important impact on the QRA has come from changes in quantum technology, and 
increasing awareness of the impact this will have. 
While notably less common than a decade ago, there remain significant groups within 
technology and cybersecurity who feel the quantum threat does not require immediate 
attention. Recent publication by the National Institute of Standards and Technology (NIST) 
of standards for Post Quantum Cryptography (PQC) algorithms, as well as their adoption 
into Transport Layer Security (TLS) and other security protocols are changing these 
attitudes, and it is far more common to find organizations are interested in quantum-safe 
solutions and are seeking a roadmap to achieve quantum safety. 
The original QRA process focused on analyzing threats and vulnerabilities but provided 
rather generic suggestions of how to address them. This was not because it was 
unimportant but because there were too many elements missing for the QRA to 
recommend solutions or specific products. Products were being marketed as quantum 
safe during this period, but with no accepted standards or certification processes these 

1 A Methodology for Quantum Risk Assessment”; Michele Mosca and John Mulholland; Global Risk Institute, January 2017; https://globalriskinstitute.org/publication/a-methodology-for-quantum-risk-assessment/

could lead to solutions that would need to evolve as quantum technology matured. 
Instead, the QRA recommended taking action on fundamental issues that would prepare 
the organization for the migration to quantum safety. These recommendations required 
little capital investment but were intended to focus attention on the influence cryptography 
has on the organization’s security policy, infrastructure, processes and operations. 
The 2024 publication by NIST 2 of standards for PQC marks a significant evolution in 
cryptography, and in the potential for products to offer interoperable quantum-safe 
products. Globally, regulatory bodies in government and industry are establishing 
requirements or recommendations that include timelines for migrating to quantum-safe 
cryptography. 
In this environment, the QRA methodology has evolved. It continues to address quantum 
risk as the core issue but puts greater emphasis on establishing the organization’s current 
state of readiness to undertake their quantum migration process. More broadly, it also 
examines how organizational resilience is affected by cryptographic risk factors, and how 
dependencies can cause the failure of a significant cryptographic algorithm to cascade 
throughout the infrastructure. 
With this information, an organization can not only begin planning their roadmap for 
migration to quantum safety, but also to improving their overall cryptographic resilience. 
Strategic Considerations 
The quantum migration process also represents an opportunity to address strategic 
security issues that should concern organizations that protect valuable information or 
critical infrastructure. The quantum threat currently being addressed exemplify the 
difficulty of dealing with threats that affect fundamental systems design and architecture. 
We have known of the quantum threat since the mid 1990’s, and we hope to have solutions 
in place for critical systems by the early 2030’s. It has taken more than thirty years to 
address this problem, yet there are still security practitioners who do not see a difference 
between this problem and a typical cybersecurity attack. 
As we plan migration strategies to address the current threat, we recommend attention to 
strategic issues such as cryptographic resilience and management of cryptographic trust. 
Sufficient cryptographic agility can reduce migration times in the future. However, agility 
doesn’t protect the long-term confidentiality of recorded transmissions and doesn’t 
guarantee ongoing security when there isn’t sufficient advanced warning of a problem. 

2 NIST Post-Quantum Cryptography Project; https://www.nist.gov/pqcrypto

PQC is the main focus for many organizations, but alternative methods, using symmetric keys for example, could be employed to diversify security strategies. Defence-in-depth approaches that reduce dependence on a single point of failure will buy time to address future architectural issues. We might not get a thirty-year warning the next time this happens.

Revised QRA Methodology 
The QRA methodology continues to focus on identifying quantum vulnerabilities and 
prioritizing the organizational assets that will be impacted by them. The process does not 
require direct access to systems or data; rather it relies on interviews with Subject Matter 
Experts (SMEs) to obtain the details required to conduct the analysis. 
The goal of these interviews is to gather information about cryptography in the context of 
the applications and infrastructure that rely on it. This approach does not furnish the 
exhaustive lists of cryptographic algorithms that can be detected by automated inventory 
tools, but it does uncover the capabilities that receive the most attention from SMEs and 
operations staff and is valuable in establishing operational context. A comprehensive 
cryptographic inventory can be created by using elements from both approaches, and 
many international authorities include a QRA in their “best practices”. 
The most important asset protected by cryptography is usually information, and one of the 
outcomes of a QRA is to predict the quantum risk associated with sensitive information. 
We accomplish this using the Mosca Inequality (x + y > z ?) which states if the sensitive 
lifetime of your information (x) plus the time required to complete your quantum migration 
(y) is greater than the time before a CRQC is developed, then you will be unable to 
guarantee protection of your sensitive information. 
A growing concern is that for some organizations with a large, distributed infrastructure, the 
migration time alone is approaching the period where there is a reasonable risk of a CRQC 
being developed. Organizations in this state will need to prioritize their migration efforts to 
ensure protection of their most critical assets. 
Phase 1: Identify Assets 
There is an old adage that you cannot manage what you cannot measure, so identification 
of cryptographic assets remains a top priority for organizations contemplating PQC 
migration. 
This first phase identifies cryptographic assets and other assets impacted by or dependent 
on cryptography, works to consolidate this data and to identify missing information (gaps) 
that will be important during quantum migration. By combining the knowledge of their 
SMEs with existing procurement or management records, most organizations find they 
have considerable asset information already available. 
There are commercial inventory tools that can furnish and maintain a comprehensive view 
of cryptography in the enterprise, and these can provide valuable input to PQC migration 
planning. However, cryptographic risk can often be assessed using information already 
available from existing management processes; there is usually little need to wait for the 
evaluation and integration of new inventory tools to begin the process. They provide a 
comprehensive view of cryptographic assets that will strengthen and validate an 
assessment, but they are not a prerequisite to initiating effective risk assessment and 
mitigation. 
The goals of this phase of the QRA: 
▪ Identify the nature and the context for cryptography that is currently in use, including 
the security provided and how it will be impacted by quantum technology. This 
process should also identify the roots of trust that are the foundation of cryptographic 
trust; 
▪ List assets that have some dependence on cryptography (policy, information, 
infrastructure, applications, processes), and identify desired changes or outcomes; 
▪ Identify cryptographic artifacts stored or distributed in the enterprise that must be 
preserved or transitioned during the migration to PQC (signed or encrypted 
documents, distributed certificates, long term root keys); 
▪ Evaluate current cryptographic capabilities to identify quantum vulnerabilities, and 
establish how these impact the security of organizational assets; 
▪ Identify the vendors / sources of assets that will be affected by the quantum migration 
process. 
Phase 2: State of Quantum technologies 
QRA’s have generally focused on discussing the current state of quantum computing 
technologies during this phase. This continues to be important in order to identify “z”, the 
factor in the Mosca Inequality that establishes the probability timeline for the emergence of 
a CRQC. 
Increasingly, PQC related security policy is being driven by external sources. In 2025 
statements have been issued by government, industry or regulatory agencies in many 

countries that furnish recommendations or guidance on timelines for PQC adoption. So far, most of these stop short of creating mandatory requirements that apply to non-government entities. Nonetheless, many organizations are influenced by such statements, and their quantum migration schedule is being established to meet these timelines. While security policy may be driven by external forces, a risk analysis is driven by the likelihood and impact of a threat, and for a QRA this threat is the emergence of quantum computers. We know that the impact of this threat will be huge, essentially nullifying the cryptographic security used in most of our digital infrastructure. It is much more difficult to predict the likelihood, since no one can say for certain when a CRQC will emerge. Since 2019 the Global Risk Institute (GRI) has published an annual report estimating the timeline of the threat posed to cybersecurity by quantum computers. The most recent data was published in 2024 3, and gathered the opinions of a wide range of experts in the field of quantum computing research. It provides a rich source of information for those interested in the current state of quantum technology, a discussion of physical and logical qubits, error correction, fault tolerance and many other areas related to quantum technology. It also contains the results of a survey of quantum technology experts, who were asked to respond to the question: “Please indicate how likely you estimate that a quantum computer, able to factorize a 2048-bit number in less than 24 hours, will be built within the next 5 years, 10 years, 15 years, 20 years, and 30 years.” While no one can say with certainty when a CRQC will emerge, this report represents the collected opinions of leading experts in quantum technology. In a QRA this information becomes the basis for the Quantum Risk Timeline which represents “z” in the Mosca Inequality. The probabilistic nature of “z” requires it to be presented as a timeline showing increased likelihood that a quantum computer will emerge over time.

3 2024 Quantum Threat Timeline Report; Dr. Michele Mosca, evolutionQ Inc. & Dr. Marco Piani, evolutionQ Inc; Global Risk Institute; November 2024. https://globalriskinstitute.org/publications/2024-quantum-threat timeline-report/

2024 2029 2034 2039 2044 2049 2054 0% <10% 25% 50% 70% 80% 85% Quantum Risk Timeline: a probabilistic estimate of the time required for the development of a CRQC capable of defeating current asymmetric cryptography.

Phase 3: Identify Threats 
The development of a CRQC does not represent a threat per se; it is their use by a threat 
actor that creates the threat. 
The QRA investigates current threat actors currently of concern to an organization and 
considers the likelihood that they have the motivation and resources to effectively employ 
quantum computers in their attacks. 
This is a factor when considering the probability of attacks such as Harvest-Now-Decrypt 
Later (HNDL). Not all threat actors have the resources to undertake such a strategic attack, 
or the motivation that leads to the long-term planning that this requires. However, if an 
organization is the target of a threat that can plan and execute an HNDL attack, it radically 
changes the timeline for the quantum threat. Sensitive information with long lifetimes in 
transit today over public networks is at risk in this scenario. 
After evaluating the threat actors likely to employ quantum computers, we consider how 
long will it likely take for them to access and effectively use the technology after the 
development of a CRQC and call this value z’. 
Phase 4: Evaluate Risk Factors 
The QRA interviews are designed to uncover quantum vulnerable cryptography, as well as 
its impact on the infrastructure, applications, and processes used by the organization. 
While these uncover specific risk factors, they also reveal the complexity of the 
environment and the nature of the sensitive information and assets being protected. 
This phase identifies specific risks related to quantum vulnerable cryptography but also 
seeks to uncover secondary risks related to the introduction of new cryptography that may 
affect migration costs or timelines. 
This phase also quantifies the other factors needed to calculate the Mosca Inequality: 
▪ x = information lifetime, how long does sensitive information remain sensitive? This is 
not the same as the retention period, since we do not know how long an attacker 
might retain quantum-vulnerable information. 
▪ y = migration time, what is the time required to migrate cryptography, applications, 
infrastructure and processes to a quantum-safe state? This is often broken into the 
time required to migrate critical assets, and time needed to migrate the entire 
environment. 
Phase 5: Calculate Quantum Risk 
Having identified the quantum vulnerable assets, we now estimate the time until a threat 
actor will be able to exploit them. 
Using the factors gathered in the previous phases, we adapt the Mosca Inequality to 
produce an offset to the Quantum Risk Timeline (offset = x + y – z’) that is used to calculate 
the Quantum Migration Timeline. This predicts the increasing risk to sensitive information 
and assets, based on when the organization begins their quantum migration process. It 
illustrates that while a CRQC is likely years away, the risk to organizational assets is present 
today. 
Phase 6: Acting to address Quantum Risk 
We have established the quantum risks for the organization and estimated the timeframe 
when they should be addressed by undertaking a migration to quantum safety. The last 
phase of the QRA evaluates the organization’s current state of readiness to undertake this 
migration. 
Information gathered during the QRA is reorganized into streams of information required or 
work to be undertaken in preparation for migration. This is then used to produce a series of 
metrics representing the current state of the organisation, and their readiness to begin their 
migration. 
The migration process is not addressed in the QRA, but the current state analysis does use 
the same workstream metrics that are employed when developing a Quantum Roadmap. 
These workstreams, and the evaluation process used to produce metrics are described 
below. 

2020 2025 2030 2035 2040 25% 50% 70% 80% 85% Quantum Migration Timeline: Estimates the increasing quantum risk based on the date the quantum migration begins. This example has an offset of 14 based on assumptions of x=10, y=6, z’=2

Current State Workstreams: 
A wide range of organizational functions are examined when analyzing current state or 
developing a quantum roadmap. We combine these functions into workstreams, specific 
areas of work that will be addressed during the quantum migration process. 
Information gathered during the QRA is used to examine the organization’s current state in 
each workstream, and the following briefly summarises these workstreams. 
A: Policy & Governance: Considers the policy framework that establishes the 
organization’s expectations for development of technical infrastructure, and governance 
processes used in its management. 
B: Stakeholders: Activities that identify or collaborate with those involved with or 
impacted by the quantum migration. Stakeholders could be internal or external to the 
organization. 
C: Supply Chain: Investigates those who supply current cryptographic products, their 
plans and timelines for incorporating PQC, and potentially alternative sources of supply. 
D: Infrastructure, Applications, Operations: Operational activities related to installing, 
using, managing or maintaining systems, networks, applications and related services. 
The focus is to understand which of these are dependent on cryptography or implicated 
in delivering cryptographic security. 
E: Asset Inventory, Discovery, Provenance: Activities conducted to compile thorough 
inventories of critical assets, which could be systems, applications, information, 
processes, and cryptography. Inventories already exist to some degree in most 
organizations, but tools may be needed to deliver comprehensive inventories. Relating 
inventory items to cryptographic dependency can be critical to prioritizing PQC 
migration activities. 
F: Baseline Performance Tracking: Capturing statistics related to current operational 
performance should begin before commencing any migration related activities. This 
performance baseline will assist in identifying the impacts as PQC is introduced and 
may be able to assist in troubleshooting during the migration process. 
G: PQC Maturity, Standards, Availability: The state of quantum cryptography continues to 
evolve, and this will continue during the migration process. Quantum standards, their 
degree of adoption, certification and industry acceptance will all play a role in the 
timeline and availability of PQC products. 
H: Prioritized System Migration Plan: Information from the previous workstreams will be 
gathered, collated and used to assemble the quantum migration plan. This is not 
evaluated until information from prior workstreams is available to create the migration 
plan. 
I: Quantum Migration Process: These are the activities related to the actual quantum 
migration, including review, validation, feedback and reporting procedures. This 
workstream is not relevant until the organization begins executing their quantum 
migration plan. 
Current State Analysis 
The information gathered during the QRA process is evaluated to establish the current state 
of an organization in these workstreams. Organizations are often in different states for each 
workstream. In some cases, they may already be undertaking migration related activities 
while in others they may still be gathering relevant information. Taken together the 
information from these workstreams can be used to establish the current state of migration 
readiness and to indicate where more attention must be focused. 
The following model is used to establish a qualitative measure of the current state for each 
workstream. 

| 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- |
| Learning | Discovering | Prioritizing | Mitigating | Transitioning | Validating |

When assigning a state score to a workstream, we apply the following considerations to it: 1- Learning: Is the organization learning the nature or impact of the quantum threat for activities related to this workstream? 2- Discovering: Is the organization actively gathering or collating information related to this workstream? (gathering inventory data or processing statistics, following technology or Industry developments) 3- Prioritizing: Is the organization using cryptographic dependencies and organizational priorities to evaluate risks or impacts of the quantum threat? Such information will be used to prioritize migration activities while constructing the migration plan. 4- Mitigating: Has the organization’s understanding of migration risks, impacts and/or dependencies matured to the point where steps can be taken to address them? (influencing stakeholders, conducting evaluations, proof-of-concept testbeds, limited deployments)

5- Transitioning: Is the organization undertaking migration activities, or actions that are prerequisite for PQC migration in this workstream? (implementing policy changes, updating network protocols, changing operational processes, implementing PQC) 6- Validating: Is the organization evaluating the impact or results of migration related changes? (feedback from testbeds or proof-of-concept installations, reviews of policy updates or operational process changes) The scores from each workstream are combined to calculate a current state metric that measures the organization’s overall preparedness to begin the quantum migration process. There are more than 50 organizational functions that are examined when developing a quantum roadmap, and the QRA process produces data relevant to many of these. This information is used to produce the current state score for each workstream, and these results are combined to create an overall state score. When an organization achieves the Mitigating state with an overall current state score of 4 or higher, it is ready to begin quantum migration.

Conclusion 
The QRA process is designed to examine, analyze and identify quantum vulnerabilities and 
the risk they pose to an organization’s sensitive assets and information. It also provides 
insights into the time required to address these vulnerabilities before they can be exploited 
due to the development of a CRQC. It provides insights intended to turn a potential crisis 
into something more akin to a lifecycle management project. 
The QRA process is very focused on the current environment and concludes with an 
analysis of the organization’s current state using a set of metrics that are highly relevant to 
any organization planning their PQC migration. It is an excellent way for an organization to 
obtain specific information about the impact of the quantum threat on their own 
infrastructure, and their readiness to address it. 
The next step for many organizations will be to develop a Quantum Roadmap, which 
focuses on planning the migration to the desired future state, one of quantum safety while 
managing the costs and operational impacts. 
While planning the process to achieve this goal, thought should be given to improving the 
overall robustness and resilience of our digital environments. One lesson learned from 
dealing with this quantum challenge is that some problems do not have quick or easy 
solutions, and the best way to address them is to forestall them before they emerge. 
Implementing layered, agile security solutions using diverse security strategies (PQC and 

symmetric key, for example) may improve our resistance to daily cyber events as well as preparing us to handle large scale challenges such as the one represented by the quantum threat.

© 2025 evolutionQ. This “An Updated Methodology for Quantum Risk Assessment” published under license by the Global Risk Institute in Financial Services (GRI). The views, and opinions expressed by the authors are not necessarily the views of GRI. “An Updated Methodology for Quantum Risk Assessment” is available at www.globalriskinstitute.org. Permission is hereby granted to reprint the “An Updated Methodology for Quantum Risk Assessment” on the following conditions: the content is not altered or edited in any way and proper attribution of the authors and GRI is displayed in any reproduction.

"
NIST Report Provides Guidelines for Transition to Post-Quantum Cryptography Standards | NIST,Chad Boutin,https://www.nist.gov/news-events/news/2026/10/nist-report-provides-guidelines-transition-post-quantum-cryptography,,2026-10-27,"NIST Report Provides Guidelines for Transition to Post-Quantum Cryptography Standards | NIST

# NIST Report Provides Guidelines for Transition to Post-Quantum Cryptography Standards

October 27, 2026 

- A finalized report will help organizations transition to NIST’s post-quantum standards, which are necessary to withstand attacks by future quantum computers.
- The report identifies existing quantum-vulnerable cryptographic standards and the quantum-resistant standards that are designed to replace them. 
- This report describes the timelines and migration activities for federal agencies, and it can serve as a key resource for technology providers and organizations that are developing their quantum-readiness road maps.

 Credit: J. Wang/NIST and Shutterstock 

In August 2024, the National Institute of Standards and Technology (NIST) released post-quantum cryptography (PQC) standards made to withstand the assault of a future quantum computer. Now, the agency has released its high-level road map to help organizations switch to these standards. 

The report, Transition to Post-Quantum Cryptography Standards (NISTIR 8547), outlines NIST’s official approach and timelines for transitioning away from quantum-vulnerable algorithms to quantum-resistant standards. It is the core technical document meant to inform federal agencies, industry partners and standards organizations about what needs to change and when during the migration to PQC standards — a cryptographic modernization with details that will vary by organization but timelines that apply broadly.

“The report describes different use cases and says why one migration might take longer than another,” said NIST mathematician Dustin Moody, who heads the PQC standardization project. “We understand there’s not one strategy that fits all use cases, and we want to help people handle their migration while staying abreast of what’s changing.”

While quantum computers are still in development, a sufficiently powerful device — known as a cryptanalytically relevant quantum computer — would threaten the encryption methods that protect our confidential electronic information, from email messages to financial statements. Even though the transition to PQC is beginning before such a device appears, today’s encrypted data is already at risk from the “harvest now, decrypt later” threat, where adversaries collect sensitive data now with the intention of decrypting it when quantum technology matures. This threat is one of the main reasons why the transition to PQC is urgent, driving the need to make changes on a well-considered schedule.

National Security Memorandum 10 established the year 2035 as the primary target for completing the migration to PQC across federal systems. Executive Order 14412 accelerated this timeline, requiring federal high-value assets and high-impact systems to migrate by 2030 for key establishment and 2031 for digital signatures. NISTIR 8547 supports these migration timelines. While the memorandum applies specifically to federal systems, many organizations that work with the federal government will be affected as well. 

The NIST report identifies quantum-vulnerable algorithms among NIST’s existing cryptographic standards. The report then provides the transition plan for the quantum-vulnerable algorithms in these standards, referencing the post-quantum algorithm standards NIST published in 2024.

“We lay out how certain encryption algorithms people are using today will get phased out,” Moody said. “It’s important to know how a given algorithm might be disallowed in federal systems after a certain date, for instance, or whether it will be allowed but at the user’s own risk. Factors like this can help an organization plan.”

Because migration is a logistically complex undertaking, the report also helps delineate the numerous factors that organizations should consider to complete the process. Not only are an organization’s own system components important, but also its entire cryptographic supply chain. 

Some actions may take priority over others, Moody said. For example, because of the “harvest now, decrypt later” threat, organizations might prioritize migrating to the PQC key establishment standard (FIPS 203) for data that is particularly sensitive or needs to be kept secure for a long time.

The report also discusses the option of taking a hybrid approach, in which an organization hedges its bets by combining conventional encryption with PQC, akin to using two padlocks on a door instead of one. NIST accommodates this option, which has the advantage of being more conservative from a security standpoint but also demands more computational resources. 

The publication’s contents complement the migration to PQC guidelines project at NIST’s National Cybersecurity Center of Excellence (NCCoE). The project has established a cross-sector collaboration focused on the use of the NIST PQC standards — working on demonstrations of cryptographic visibility and risk management practices to prioritize migration to PQC. The project aims to highlight considerations of cryptographic agility and demonstrations of PQC implementations to support migration timelines.

“The new report can help you understand the standards and requirements of the migration,” Moody said, “while the NCCoE project can show you the practical tools and blueprints to get the job done.”

## Media Contact

- Chad Boutin

 charles.boutin@nist.gov 

 (301) 975-4261 

### HEADQUARTERS

 100 Bureau Drive Gaithersburg, MD 20899 301-975-2000"
Quantum-Readiness: Migration to Post-Quantum Cryptography,Cybersecurity and Infrastructure Security Agency (CISA) seal,https://www.nccoe.nist.gov/sites/default/files/2023-08/quantum-readiness-fact-sheet.pdf,,,"This document is marked TLP:CLEAR. Recipients may share this information without restriction. Information is subject to standard copyright rules. For more information on the Traffic Light Protocol, see https://www.cisa.gov/tlp.

As of August 17, 2023

TLP:CLEAR

cisa.gov central@cisa.gov @CISAgov @CISACyber @cisagov

TLP:CLEAR

## QUANTUM-READINESS: MIGRATION TO POST-QUANTUM CRYPTOGRAPHY

### BACKGROUND

The Cybersecurity and Infrastructure Security Agency (CISA), the National Security Agency (NSA), and the National Institute of Standards and Technology (NIST) created this factsheet to inform organizations — especially those that support Critical Infrastructure — about the impacts of quantum capabilities, and to encourage the early planning for migration to post quantum cryptographic standards by developing a Quantum-Readiness Roadmap. NIST is working to publish the first set of post-quantum cryptographic (PQC) standards, to be released in 2024, to protect against future, potentially adversarial, cryptanalytically-relevant quantum computer (CRQC) capabilities. A CRQC would have the potential to break public-key systems (sometimes referred to as asymmetric cryptography) that are used to protect information systems today.

### WHY PREPARE NOW?

A successful post-quantum cryptography migration will take time to plan and conduct. CISA, NSA, and NIST urge organizations to begin preparing now by creating quantum-readiness roadmaps, conducting inventories, applying risk assessments and analysis, and engaging vendors. Early planning is necessary as cyber threat actors could be targeting data today that would still require protection in the future (or in other words, has a long secrecy lifetime), using a catch now, break later or harvest now, decrypt later operation. Many of the cryptographic products, protocols, and services used today that rely on public key algorithms (e.g., Rivest-Shamir-Adleman [RSA], Elliptic Curve Diffie-Hellman [ECDH], and Elliptic Curve Digital Signature Algorithm [ECDSA]) will need to be updated, replaced, or significantly altered to employ quantum-resistant PQC algorithms, to protect against this future threat. Organizations are encouraged to proactively prepare for future migration to products implementing the post-quantum cryptographic standards. This includes engaging with vendors around their quantum-readiness roadmap and actively implementing thoughtful, deliberate measures within their organizations to reduce the risks posed by a CRQC.

### ESTABLISH A QUANTUM-READINESS ROADMAP

While the PQC standards are currently in development, the authoring agencies encourage organizations to create a quantum-readiness roadmap by first establishing a project management team to plan and scope the organization’s migration to PQC. Quantum-readiness project teams should initiate proactive cryptographic discovery activities that identify the organization’s current reliance on quantum-vulnerable cryptography. Systems and assets with quantum vulnerable cryptography include those involved in creating and validating digital signatures, which also incorporates software and firmware updates. Having an inventory of quantum-vulnerable systems and assets enables an organization to begin the quantum risk assessment processes, demonstrating the prioritization of migration. Lead by an organization’s Information Technology (IT) and Operational Technology (OT) procurement experts, the inventory should include engagements with supply chain vendors to identify technologies that need to migrate from quantum-vulnerable cryptography to PQC.

Commercial Routing Assistance QUANTUM-READINESS: MIGRATION TO POST-QUANTUM CRYPTOGRAPHY cisa.gov central @cisa.dhs.gov @CISA.gov @CISACyber @cisa.gov As of August 17, 2023

TLP:CLEAR

TLP:CLEAR

Organizations are often unaware of the breadth of application and functional dependencies on public-key cryptography that exist within the products, applications, and services widely deployed within their operational environments, leading to a lack of visibility. The project team should lead the creation of such an inventory. The team should also include the organization’s cybersecurity and privacy risk managers who can prioritize the assets that would be most impacted by a CRQC, and that would expose the organization to greater risk.

### PREPARE A CRYPTOGRAPHIC INVENTORY

• Having an inventory of quantum-vulnerable technology and associated criticality of the data enables an organization to begin planning for risk assessment processes to prioritize its migration to PQC. This cryptographic inventory will: o Help an organization become quantum-ready — a state where a CRQC is not a threat, o Help an organization prepare a transition to zero trust architecture, o Help identify or correlate outside access to datasets, as those are more exposed and at higher risk, and o Inform future analysis by identifying what data may be targeted now and decrypted when a CRQC is available. 
• Organizations should create a cryptographic inventory that offers visibility into how the organization leverages cryptography in its IT and OT systems. Cryptographic discovery tools should be used to identify quantum vulnerable algorithms in: o Network protocols, used to identify quantum-vulnerable algorithms in network protocols that allow traceability o Assets on end user systems and servers, including applications and associated libraries, both within application functionality and for firmware and software updates, and o Cryptographic code or dependencies in the continuous integration/continuous delivery development pipeline. Note: Discovery tools may not be able to identify embedded cryptography used internally within products, hindering discoverability or documentation. Organizations should ask vendors for lists of embedded cryptography within their products. 
• Organizations should include in their inventory when and where quantum-vulnerable cryptography is being leveraged to protect the most sensitive and critical datasets and include estimates on length of protection for these datasets. Organizations should: o Correlate cryptographic inventory with inventories available from existing programs, such as Asset Inventory, Identity, Credential, and Access Management, (ICAM), Identity & Access Management (IdAM), Endpoint Detection and Response (EDR), and Continuous Diagnostics and Mitigation (CDM), o Understand which systems and protocols are being used to move or access their most sensitive and critical datasets, and o Identify quantum-vulnerable cryptography that protects critical processes, especially for Critical Infrastructure. 
• Organizations should feed the quantum-vulnerable inventory into their risk assessment process, allowing risk officials to prioritize where to ensure use of PQC as soon as it is available. 

DISCUSS POST-QUANTUM ROADMAPS WITH TECHNOLOGY VENDORS CISA and the authoring agencies encourage organizations to start engaging with their technology vendors to learn about vendors’ quantum-readiness roadmaps, including migration. Solidly built roadmaps should describe how vendors plan to migrate to PQC, charting timelines for testing PQC algorithms and integration into products. This applies to both on premises commercial-off-the-shelf (COTS) and cloud-based products. Ideally, vendors will publish their own PQC roadmap, framing their commitment to implementing post-quantum cryptography. The authoring agencies also urge organizations to proactively plan for necessary changes to existing and future contracts. Considerations should be in place ensuring that new products will be delivered with PQC built-in, and older products will be upgraded with PQC to meet transition timelines.

Commercial Routing Assistance QUANTUM-READINESS: MIGRATION TO POST-QUANTUM CRYPTOGRAPHY cisa.gov central @cisa.dhs.gov @CISA.gov @CISACyber @cisa.gov As of August 17, 2023

TLP:CLEAR

TLP:CLEAR

SUPPLY CHAIN QUANTUM-READINESS 
Organizations should develop an understanding of their reliance/dependencies on quantum-vulnerable cryptography in 
systems and assets, as well as how the vendors in their supply chain will be migrating to PQC. As noted above, 
understanding your organization’s dependencies on quantum-vulnerable cryptography involves discovering where 
quantum-vulnerable algorithms are used in current IT and OT systems and devices (custom-built or COTS) and in the 
organization’s reliance on cloud services, ensuring that plans will reduce as much quantum risk as feasible and meet the 
organization’s transition strategy. 

Organizations should also begin to ask their vendors how they are addressing quantum-readiness and supporting migration to PQC. Additional considerations:

• Prioritization should be given to high impact systems, industrial control systems (ICSs), and systems with long term confidentiality/secrecy needs. 
• If an organization discovers quantum-vulnerable cryptography in its custom-built technologies, it should identify the risk to data or functions that rely on those technologies. The organization could either migrate to PQC within those technologies or develop system security upgrades that mitigate the risk of their continued use. Custom built products, especially those in older systems, will likely require the most effort to make quantum-resistant. 
• For COTS products, engagement with vendors on their PQC roadmap is critical. Migration to PQC should be viewed as an IT/OT modernization effort. An organization’s quantum-readiness roadmap should include details of when and how each COTS vendor plans to deliver updates or upgrades to enable the use of PQC, as well as the expected cost associated with migration to PQC. 
• For cloud-hosted products, organizations should engage with their cloud service providers to understand the provider’s quantum-readiness roadmap. Once PQC standards are available, engagements should evolve to focus on how to enable the use of PQC, for example through configuration changes or application updates. 

### TECHNOLOGY VENDOR RESPONSIBILITIES

Technology manufacturers and vendors whose products support the use of quantum-vulnerable cryptography should begin planning and testing for integration. CISA, NSA, and NIST encourage vendors to review the NIST-published draft PQC standards, which contain algorithms, with the understanding that final implementation specifics for these algorithms are incomplete. Ensuring that products use post-quantum cryptographic algorithms is emblematic of Secure by Design principles. Vendors should prepare themselves to support PQC as soon as possible after NIST finalizes its standards.

"