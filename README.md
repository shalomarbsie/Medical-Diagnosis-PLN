# Project Report: Medical Diagnosis via Probabilistic Logic Networks (PLN)

## 1. Project Overview
This project implements a manual **Probabilistic Logic Network (PLN)** in Python to solve a medical diagnostic problem under uncertainty. Unlike classical Boolean logic, which is deterministic (True/False), PLN allows for reasoning with "mostly true" or "likely true" statements by integrating probability theory with formal logic.

### 1.1 Objective
The goal was to design a system capable of:
*   Representing medical knowledge with uncertainty.
*   Combining multiple independent symptoms into a single diagnosis.
*   Providing a transparent "Proof Tree" to explain the reasoning process.

---

## 2. Core Concepts
### 2.1 Strength-Truth Value (STV)
The fundamental unit of truth in this system is the **STV**, consisting of:
*   **Strength ($s$):** The probability that a statement is true $[0, 1]$.
*   **Confidence ($c$):** The reliability of that probability, based on the volume of evidence ($N$).

**Mathematical Representation:**
We implement confidence using the **Lookahead ($k$)** formula:
$$c = \frac{N}{N + k}$$
Where $N$ is the total number of observations. This ensures that as evidence grows, our confidence approaches 1.0 asymptotically.

### 2.2 Inference Rules
The system utilizes four primary rules of inference:
1.  **Deduction:** Chains logic (If $A \to B$ and $B \to C$, then $A \to C$). It features **Uncertainty Decay**, where confidence decreases as the chain lengthens.
2.  **Revision:** Merges independent evidence for the same conclusion. It uses a weighted average based on the "mass" of evidence ($n$ and $N$).
3.  **Abduction:** Reverse reasoning (If $A \to B$ is known and $B$ is seen, how likely is $A$?). This implements a version of **Bayes' Theorem**.
4.  **Induction:** Creates rules by observing the overlap between two sets of data.

---

## 3. System Architecture
The implementation is purely object-oriented and consists of the following modules:

*   **`Node` Class:** Represents atoms (e.g., "High Fever", "COVID-19") and stores their population base rates.
*   **`Link` Class:** Represents the relationship between nodes, storing the STV and the "Provenance" (parents) for the proof tree.
*   **`Inference` Class:** A static utility containing the mathematical implementation of Deduction, Revision, Abduction, and Induction.
*   **`PLNEngine` Class:** The central brain. It manages the Knowledge Base (rules) and handles both **Forward Chaining** (Data-driven) and **Backward Chaining** (Goal-driven) strategies.
*   **`ProofTree` Class:** A recursive visualizer that traces the "history" of a conclusion back to the original clinical observations.

---

## 4. Case Study: COVID-19 Diagnosis
To test the system, we designed a multi-layer medical model:
1.  **Layer 1 (Symptoms):** High Fever, Persistent Cough, Loss of Taste.
2.  **Layer 2 (Pathology):** Viral Infection.
3.  **Layer 3 (Diagnosis):** COVID-19.

### 4.1 Execution Flow
*   **Forward Chaining:** The engine processed "High Fever" and "Persistent Cough" to deduce a "Viral Infection." It used the **Revision Rule** to merge these two symptoms, increasing the confidence of the infection status.
*   **Backward Chaining:** The engine was tasked with investigating "COVID-19." It found two paths: one through the "Viral Infection" and one direct path from "Loss of Taste."
*   **Synthesis:** The system merged these paths to reach a final verdict.

### 4.2 Resulting Proof Tree
The system produced a high-confidence diagnosis ($s=0.937, c=0.989$) and explained its "thought process" as follows:
*   **Path A:** COVID-19 was likely due to a Viral Infection (deduced from Fever and Cough).
*   **Path B:** COVID-19 was highly likely due to the specific symptom of Loss of Taste.
*   **Revision:** The engine prioritized the specific symptom (Path B) over the general symptoms (Path A) because Path B carried higher confidence.

---

## 5. Comparison with Temporal PLN
In the second phase of the project, this implementation was compared against advanced research regarding **Temporal and Procedural Reasoning**. 

*   **Static vs. Dynamic:** Our current implementation is "Static" (Snapshot reasoning). The research framework introduces **Temporal Predicates** $P(x, t)$ and **Sequential Connectors** ($\wedge^T$), allowing the AI to reason about the *order* and *delay* of symptoms.
*   **Diagnostic vs. Procedural:** While our system performs diagnosis (detecting what exists), the research framework supports **Cognitive Schematics**, which allows an AI to plan actions (e.g., "If I give Treatment $X$, then Outcome $Y$ will occur after Time $T$").

---

## 6. Conclusion
This project demonstrates that **Probabilistic Logic Networks** are a powerful tool for medical AI. By manually implementing STV math and inference rules, we created a system that not only handles the "gray areas" of medicine but provides a clear, traceable path for its conclusions. This addresses one of the major hurdles in modern AI: **Explainability.**

---
**Author:** Shalom Arbsie Gugsa
**Technical Trainer:** Wendwossen Dufera (iCog Labs)
**Framework:** Probabilistic Logic Networks (PLN)
