# MATH 1ZC3 source and coverage analysis

All 11 supplied files opened. Test 2 is image-only and was reviewed by rendering all ten pages. Legacy mathematical fonts in the older Final 1 and Test 1 PDFs produced inconsistent glyph extraction. Question text, layout, and the companion sources were used to identify archetypes. The generator bank uses new numbers and constructions.

## Source inventory

| Source | What it establishes |
| --- | --- |
| Anton and Kaul, *Elementary Linear Algebra*, 12th edition | Definitions and methods for systems, matrix operations, determinants, Euclidean geometry, real vector spaces, eigenspaces, diagonalization, Markov chains, Gram–Schmidt, and complex arithmetic. The standard edition’s contents list Hill ciphers as an application and omit the assigned Applications exercise text. |
| Sample Test 1 | Two forms, each with 19 academic multiple-choice items. RREF, parametrization, consistency, matrix products and transposes, elementary matrices, inverses, cofactor/adjugate calculations, determinant laws, eigenpairs, and MATLAB notation. |
| Test 1 True/False Examples | Multiple-statement reasoning about compatible matrix dimensions, inverse laws and order, symmetry, idempotence, determinant laws, and invertibility. |
| Updated Sample Test 2 | Two scanned forms with 21 and 20 visible academic items in their keys. The headers describe longer original tests. Diagonalization, powers, dynamical eigencomponents, regularity, Markov word problems, complex arithmetic and polar roots, analytic geometry, span, nonstandard operations, closure, and MATLAB. |
| Sample Exam | 44 cumulative one-mark items. High concentration of vector-space reasoning, bases, dimension, the fundamental spaces, and orthogonal projection. Also covers similarity, spectral powers, plane and line geometry, exact complex roots, orthogonal matrices, and Hill decoding. |
| Sample Exam 2 | 33 cumulative items, 150 minutes, calculator-free. Tests mixed statement recognition, intermediate Gram–Schmidt steps, coordinates in polynomial bases, Markov transitions, rank/nullity, nonstandard operations, eigenvalue invariants, and early systems through late vector-space material. The original key uses a few half-mark distractors. |
| 12th Edition Problems | Course sequence through Test 1 and Test 2 plus the post-Test-2 work in bases, dimension, fundamental spaces, Gram–Schmidt, and Hill ciphers. |
| 11th Edition Problems | Same course sequence with the chapter 4 crosswalk below and modest exercise-number changes in chapters 3 and 4. |
| 10.1.pdf | Ninth-edition online supplement on arithmetic, complex entries, and the vector interpretation of complex addition and subtraction. |
| 10.2.pdf | Ninth-edition online supplement on division, conjugation, modulus, and complex matrix arithmetic. |
| 10.3.pdf | Ninth-edition online supplement on polar form, arguments, De Moivre’s theorem, and roots. |

## Edition crosswalk

| Content | 12th edition | 11th edition |
| --- | --- | --- |
| Systems, elimination and matrix algebra | 1.1–1.7 | 1.1–1.7 |
| Determinants and Cramer’s rule | 2.1–2.3 | 2.1–2.3 |
| Euclidean vectors and geometry | 3.1–3.5 | 3.1–3.5 |
| Vector space axioms | 4.1 | 4.1 |
| Subspaces and spanning sets | 4.2 and 4.3 | 4.2 |
| Linear independence | 4.4 | 4.3 |
| Coordinates and basis | 4.5 | 4.4 |
| Dimension | 4.6 | 4.5 |
| Row, column and null spaces | 4.8 | 4.7 |
| Eigenpairs, diagonalization, Markov chains | 5.1, 5.2, 5.5 | 5.1, 5.2, 5.5 |
| Gram–Schmidt and QR | 6.3 | 6.3 |
| Complex numbers | Ninth-edition online 10.1–10.3; 12th-edition Appendix B | Same supplied supplements |
| Hill ciphers | Applications 10.13 | Applications 10.13 |

Assigned exercise numbers differ at 3.3 and 3.4 and where the 12th edition split the subspace and span section. Sample questions extend the assignment list to include rank-nullity, orthogonal-matrix properties, and selected MATLAB syntax. Chapters on general transformations, differential equations, and numerical methods are outside the evidenced scope.

## Assessment formats and emphasis

The two final profiles use a primary-topic classification of each question. Integrated questions are counted once, so nearby classifications can reasonably differ.

| Primary topic | 33-item final | 44-item final |
| --- | ---: | ---: |
| Systems and matrices | 8 | 4 |
| Determinants | 2 | 2 |
| Euclidean geometry | 3 | 5 |
| Vector spaces and orthogonalization | 13 | 22 |
| Eigenvalues and dynamics | 5 | 7 |
| Complex numbers | 2 | 2 |
| Other applications | 0 | 2 |

Common forms include compute a scalar or matrix, select a valid basis or equation, infer a parameter from a required property, recognize which claims always hold, and connect two steps such as finite-time transition and steady state. Study practice includes free answers, true/false with justification, self-scored proofs, and multipart integrated cards. The sample finals use selected responses, so simulation converts calculational archetypes to multiple choice and preserves the sample form lengths.

The coverage manifest groups closely related subtopics and labels source references using A and B for the two forms of each test, with Final 1 and Final 2 referring to the 44- and 33-item samples. A row’s ID identifies its generator in `questions.py`. The prerequisite column defines the directed graph used for learning order and remediation. Generator parts independently list the prerequisites exercised by the specific question. For example, selecting an eigenvector with a supplied eigenvalue exercises elimination without demonstrating characteristic-polynomial calculation.

The Concept Checks entries in the manifest add short recognition and definition questions drawn from the textbook. They have separate skill records and do not change the simulation blueprints.

Method Practice adds a separate set of medium-difficulty questions about setup, decisions, and common mistakes. These sit alongside the longer calculation templates under the same source topics.

The assessment reference is a mapping to original archetypes and methods. Specific assigned exercise wording and course marking rubrics were not reproduced. Sample-only MATLAB coverage focuses on core syntax. Hill-cipher coverage includes two-letter encode and decode blocks rather than the full unavailable Applications exercise set.

## F26 assignment expansion

The six user-supplied assignment answer-sheet HTML files provide 61 academic problems: 11, 12, 10, 7, 11, and 10 from Assignments 1 through 6 respectively. Assignment 2's two scantron-formatting questions are excluded. No account metadata, submission attempts, grades, downloaded scripts, or personal identifiers are retained. The mathematical data are transcribed in `assignment_bank.py` and can be practiced individually in Assignment Practice. Some source multiple-choice problems are reformatted as exact free responses or multipart tasks; answer-letter ordering and partial-credit rules are not replicated. Complex answers use a single complex expression. Answers are recomputed from the problem data, with numerical regression checks against the supplied reference answers where available.

The expansion adds 24 randomized practice families in `expanded.py`, plus 25 definition/recognition stems across six new Concept Check categories and ten decision stems across three new Method Practice categories. There are now 99 skill categories: 68 main, 20 recognition, and 11 method categories. The fixed assignment questions share skill records with their corresponding main families rather than inflating the skill count with one category per source problem.

| Assignment | Added or strengthened coverage |
| --- | --- |
| 1 | Rectangular systems and several independent parameters, row-operation traces, interpolation setup, trace identities, product entries and conformity. |
| 2 | Full inverses, noncommutative matrix equations, inverse-product order, elementary matrices, consistency constraints, symmetric/skew-symmetric parameters and commuting matrices. |
| 3 | Larger determinants and operation tracking, determinant-polynomial coefficients, adjugate rows, complete eigenspace bases, repeated-eigenvalue diagonalization and spectral powers. |
| 4 | Ratio-based transition models, finite-time versus equilibrium probabilities, exact complex arithmetic and roots, complex eigenpairs and coefficient systems. |
| 5 | Reverse interpolation, norm and cross-product identities, orthogonal residuals, nearest points, nonstandard identities/inverses, and closure in polynomial/matrix-defined sets. |
| 6 | Explicit dependence, polynomial coordinates and basis tests, full subspace projections, full three/four-vector orthonormalization, basis extension/extraction, constrained matrix dimensions and rectangular fundamental spaces. |

Additional textbook gaps addressed include §4.4 dependence witnesses, §4.5 reconstruction from coordinates, §4.6 basis extension, §4.8 selecting original-vector bases and dependency coefficients, and §6.3 complete orthogonal decompositions. Alternative valid bases and orthonormal bases are accepted. A selected-subset basis must actually use the original supplied vectors; a basis extension must retain independence with the supplied vectors. Projection tests check the residual against every spanning direction. Rectangular system tests reject missing or collapsed free parameters.

Existing positive seeds are unchanged. Fixed assignment problems use stable negative seed identifiers (minus 100 times the assignment number minus the problem number), so exported progress can regenerate the same problem. Original assignment questions are accessed through Assignment Practice; new randomized main families also enter Topic Practice, Smart Review, and the existing topic-weighted exam pools. The 33/44-question blueprints and their exclusions remain in place. This expansion does not claim an exhaustive mapping of every textbook exercise or replace introductory explanations, geometric illustrations, or proof instruction.
