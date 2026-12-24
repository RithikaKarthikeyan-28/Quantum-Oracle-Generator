# Quantum Computing Concepts Guide
### Deutsch–Jozsa & Bernstein–Vazirani Query Algorithms

This guide explains the quantum computing principles implemented in the **Quantum Oracle Generator & Query Complexity Solver** using both intuitive reasoning and exact mathematics.

---

## 1. The Black-Box (Oracle) Query Model

In query complexity, a function $f: \{0,1\}^n \to \{0,1\}$ is hidden inside a black box called an **oracle**.
Instead of inspecting the internal code of $f$, an algorithm may only query inputs $x \in \{0,1\}^n$ and observe outputs $f(x)$. Complexity is measured by the **number of oracle queries** required to solve a task with certainty.

### Reversible Quantum Oracles
Because quantum gates must be unitary (and therefore reversible), a Boolean function $f(x)$ cannot simply overwrite $x$. Instead, we allocate $n$ input qubits $|x\rangle$ and $1$ output **ancilla** qubit $|y\rangle$ and implement:

$$U_f |x\rangle |y\rangle = |x\rangle |y \oplus f(x)\rangle$$

where $\oplus$ denotes addition modulo 2 (XOR). Applying $U_f$ twice restores the original state ($U_f^2 = I$).

---

## 2. Quantum Superposition & Hadamard Gates

The single-qubit Hadamard gate maps computational basis states to equal superpositions:

$$H|0\rangle = |+\rangle = \frac{|0\rangle + |1\rangle}{\sqrt{2}}, \qquad H|1\rangle = |-\rangle = \frac{|0\rangle - |1\rangle}{\sqrt{2}}$$

Applying $H^{\otimes n}$ to $|0\rangle^{\otimes n}$ prepares an equal superposition over **all** $2^n$ bitstrings simultaneously:

$$H^{\otimes n} |0\rangle^{\otimes n} = \frac{1}{\sqrt{2^n}} \sum_{x \in \{0,1\}^n} |x\rangle$$

Meanwhile, applying $X$ followed by $H$ to the ancilla prepares $|-\rangle$:

$$|0\rangle \xrightarrow{X} |1\rangle \xrightarrow{H} |-\rangle = \frac{|0\rangle - |1\rangle}{\sqrt{2}}$$

---

## 3. Why Initialise the Ancilla to $|-\rangle$? (Phase Kickback)

The state $|-\rangle$ is an eigenstate of the bit-flip operator $X$ with eigenvalue $-1$:

$$X|-\rangle = \frac{X|0\rangle - X|1\rangle}{\sqrt{2}} = \frac{|1\rangle - |0\rangle}{\sqrt{2}} = -|-\rangle$$

When $U_f$ acts on $|x\rangle|-\rangle$:
- If $f(x) = 0$, the ancilla stays $|-\rangle$ (multiplier $+1 = (-1)^0$).
- If $f(x) = 1$, $X$ acts on the ancilla, producing $-|-\rangle$ (multiplier $-1 = (-1)^1$).

Combining both cases for every basis state $|x\rangle$:

$$U_f \left( \frac{1}{\sqrt{2^n}} \sum_{x=0}^{2^n-1} |x\rangle \otimes |-\rangle \right) = \left( \frac{1}{\sqrt{2^n}} \sum_{x=0}^{2^n-1} (-1)^{f(x)} |x\rangle \right) \otimes |-\rangle$$

This phenomenon is **phase kickback**: the ancilla never changes away from $|-\rangle$, yet the function values $f(x)$ are imprinted as relative phases $(-1)^{f(x)}$ across the entire input superposition in **one single oracle query**.

---

## 4. Quantum Interference & the Final Hadamard Layer

In general, $H^{\otimes n}|x\rangle = \frac{1}{\sqrt{2^n}} \sum_{z \in \{0,1\}^n} (-1)^{x \cdot z} |z\rangle$, where $x \cdot z = \sum_{i=0}^{n-1} x_i z_i \pmod 2$.
Applying $H^{\otimes n}$ to the post-oracle input state gives:

$$|\psi_{\text{final}}\rangle = \sum_{z \in \{0,1\}^n} \left( \frac{1}{2^n} \sum_{x \in \{0,1\}^n} (-1)^{f(x) \oplus (x \cdot z)} \right) |z\rangle$$

### Case A: Deutsch–Jozsa Algorithm
Look at the amplitude of the all-zero state $|z = 0^n\rangle$:

$$\alpha_{0^n} = \frac{1}{2^n} \sum_{x \in \{0,1\}^n} (-1)^{f(x)}$$

- **Constant function** ($f(x) = c$ for all $x$): every term equals $(-1)^c$, so $|\alpha_{0^n}| = |\pm 1| = 1$. Measurement yields `00...0` with **100% probability**.
- **Balanced function** ($f(x)=0$ on half of $\{0,1\}^n$ and $1$ on the other half): exactly $2^{n-1}$ terms are $+1$ and $2^{n-1}$ terms are $-1$, cancelling to $\alpha_{0^n} = 0$. Measurement yields `00...0` with **0% probability** (always a nonzero bitstring).
- **Query Advantage**: Deterministic classical verification requires up to $2^{n-1}+1$ queries in the worst case; Deutsch–Jozsa requires **1 query**.

### Case B: Bernstein–Vazirani Algorithm
Here $f(x) = s \cdot x \pmod 2$ for a hidden $s \in \{0,1\}^n$. Substituting into $|\psi_{\text{final}}\rangle$:

$$\alpha_z = \frac{1}{2^n} \sum_{x \in \{0,1\}^n} (-1)^{(s \oplus z) \cdot x} = \begin{cases} 1 & \text{if } z = s \\ 0 & \text{if } z \neq s \end{cases}$$

Measurement collapses directly onto $|s\rangle$ with **100% probability** in **1 oracle query** (even in 1 measurement shot), compared to $n$ classical basis queries.

---

## 5. Qiskit Little-Endian Bit Ordering

Qiskit indexes qubits $q_0, q_1, \dots, q_{n-1}$ from least significant ($q_0$) to most significant ($q_{n-1}$), formatting measurement strings as `c_{n-1}...c_1 c_0`.
Accordingly, `create_bv_oracle(secret_s)` reverses `secret_s` so MSB `secret_s[0]` controls $q_{n-1}$ and LSB `secret_s[n-1]` controls $q_0$. When all $n$ input qubits are measured into classical bits `0..n-1`, Qiskit returns `secret_s` in its exact original orientation.

---

## 6. Query Complexity vs Measurement Shots vs Simulator Runtime

- **Oracle Query Complexity**: Number of times the coherent black box $U_f$ appears in the quantum circuit (**1** in both DJ and BV).
- **Measurement Shots**: Number of independent circuit repetitions (e.g., `1024`) used to sample probabilities or mitigate finite-sample noise.
- **Classical Simulator Wall-Clock Time**: Classical CPU time spent simulating $2^{n+1}$ statevector amplitudes on a classical computer — this grows exponentially with $n$ even though the quantum circuit itself executes only **1** oracle query.

---

## 7. Quantum Noise, Circuit Fidelity & Majority Voting

On real quantum hardware, two-qubit `CX` gates experience significantly higher error rates than single-qubit gates. Under a two-qubit depolarising channel with rate $p = 0.02$:
- Every `CX` gate in the BV oracle shares the same ancilla qubit $q_n$ sequentially.
- A bit/phase error on the ancilla midway through the oracle propagates into **correlated multi-bit errors** on subsequent qubits (creating Hamming-distance $2, 3, \dots$ error clusters).
- **Majority-Vote Post-Processing**: Taking the majority bit across repeated shots/runs can recover $s$ when each bit's marginal error probability remains strictly below $50\%$, but fails under systematic bias ($\ge 50\%$) or heavy correlated ancilla faults, and trades single-shot efficiency for statistical repetition.
