<picture><source media="(prefers-reduced-motion: reduce) and (max-width: 640px)" srcset="assets/hero-phone-still.svg"><source media="(prefers-reduced-motion: reduce)" srcset="assets/hero-still.svg"><source media="(max-width: 640px)" srcset="assets/hero-phone.svg"><img src="assets/hero.svg" width="100%" alt="PRITAM, built as a steel truss bridge that carries a rolling load and then becomes a neural network. Pritam Chavhan, AI Engineer, GenAI developer and technical product builder. Engineering intelligence. Building what's next. AI-ML and Agentic AI, IIT Gandhinagar."></picture>

### I trained to build things that hold weight. Now I build AI that has to.

In civil engineering you follow the load until it reaches the ground. I build AI the same way: find what the answer rests on, check that it holds, and say so when it doesn't.

<p align="center">
  <a href="https://pritamchavhan.vercel.app"><img src="assets/links/portfolio.svg" height="40" alt="Break my bridge: my portfolio"></a>&nbsp;
  <a href="https://linkedin.com/in/pritam-chavhan-8581b6421"><img src="assets/links/linkedin.svg" height="40" alt="LinkedIn"></a>&nbsp;
  <a href="https://github.com/Pritam-chavhan?tab=repositories"><img src="assets/links/github.svg" height="40" alt="All repositories"></a>&nbsp;
  <a href="mailto:pritam14chavhan@gmail.com"><img src="assets/links/email.svg" height="40" alt="Email"></a>
</p>

<picture><source media="(max-width: 640px)" srcset="assets/selected-work-phone.svg"><img src="assets/selected-work.svg" width="100%" alt="Selected work"></picture>

<a href="https://knot-tau.vercel.app"><picture><source media="(max-width: 640px)" srcset="assets/work/knot-phone.svg"><img src="assets/work/knot.svg" width="100%" alt="KNOT. Campus email goes in, who's going comes out. Live at IIT Gandhinagar."></picture></a>

A language model reads the college inbox and publishes the events it's sure about. The rest wait for a person. Students see who's going, join, and chat. I founded it, designed it and wrote the code, which stays private because real students use it.

`Next.js` `TypeScript` `PostgreSQL` `Supabase`

**[Open KNOT](https://knot-tau.vercel.app)** or **[read the case study](https://github.com/Pritam-chavhan/knot-showcase)**

<br>

<a href="https://mirro-board.vercel.app"><picture><source media="(max-width: 640px)" srcset="assets/work/mirro-phone.svg"><img src="assets/work/mirro.svg" width="100%" alt="Mirro. Everyone moves at once. AI sorts the mess."></picture></a>

A whiteboard where two people can type in the same note, and both keep their words. Offline edits merge when you reconnect. The AI groups notes into themes, turns a sentence into an editable diagram, and drafts next steps. Its work lands as a normal edit, so anyone can undo it.

`TypeScript` `React` `Node.js` `WebSockets` `Yjs` `PostgreSQL` `Redis` `Gemini`

**[Open Mirro](https://mirro-board.vercel.app)**, **[watch the 3-minute film](https://mirro-board.vercel.app/watch)** or **[read the code](https://github.com/Pritam-chavhan/mirro)**

<details>
<summary><b>See the architecture</b></summary>
<br>

<picture><source media="(max-width: 640px)" srcset="assets/architecture/mirro-phone.svg"><img src="assets/architecture/mirro.svg" width="100%" alt="Browsers sync over websockets to two servers. Redis keeps the servers in step. Postgres stores the board and the AI job queue. A separate worker calls Gemini."></picture>

</details>

<br>

<a href="https://clause-finder.streamlit.app"><picture><source media="(max-width: 640px)" srcset="assets/work/clause-finder-phone.svg"><img src="assets/work/clause-finder.svg" width="100%" alt="Clause Finder. Every quote is checked in code before you see it. 12 of 12 words match."></picture></a>

Ask about Gujarat's building rules in everyday words. Code checks every quote and number against the clause, then a second model call checks that the clause fits the question. If either fails, the answer is withheld. It's a prototype: the right clause was in the top five for 84% of 19 held-out questions, against 63% for keyword search.

`Python` `BM25` `MiniLM embeddings` `Rank fusion` `Gemini` `Streamlit`

**[Ask it a question](https://clause-finder.streamlit.app)** or **[read the code](https://github.com/Pritam-chavhan/clause-finder)**

<details>
<summary><b>See the architecture</b></summary>
<br>

<picture><source media="(max-width: 640px)" srcset="assets/architecture/clause-finder-phone.svg"><img src="assets/architecture/clause-finder.svg" width="100%" alt="A question is matched to regulatory terms, searched by keyword and meaning, merged, and drafted by Gemini. Code checks the quotes, then a second model call reviews the answer. It either passes or is withheld."></picture>

</details>

<br>

<a href="https://github.com/Pritam-chavhan/MedRAG"><picture><source media="(max-width: 640px)" srcset="assets/work/medrag-phone.svg"><img src="assets/work/medrag.svg" width="100%" alt="MedRAG. 616 guideline pages, one dot each. Lines reach out to the pages that hold each answer."></picture></a>

Searches the WHO malaria and 2022 heart failure guidelines, reranks the best passages, and cites the page. If the passages don't support an answer, it says so. It found an expected page in the top five for all 13 test questions, a small set I made by hand. For learning, not medical advice.

`Python` `Sentence Transformers` `BM25` `Cross-encoder reranking` `PyMuPDF` `Gemini`

**[Read the code](https://github.com/Pritam-chavhan/MedRAG)**

<details>
<summary><b>See the architecture</b></summary>
<br>

<picture><source media="(max-width: 640px)" srcset="assets/architecture/medrag-phone.svg"><img src="assets/architecture/medrag.svg" width="100%" alt="Two PDFs become page text and 700-token chunks. A question gets a domain check, two searches, rank fusion and reranking, then a cited answer from Gemini or a statement that evidence is insufficient."></picture>

</details>

<br>

<picture><source media="(max-width: 640px)" srcset="assets/method-phone.svg"><img src="assets/method.svg" width="100%" alt="How I build. 1, start with the problem. 2, design the structure. 3, build it for real. 4, put a load on it and measure where it bends. 5, strengthen the weak member and repeat."></picture>

<picture><source media="(max-width: 640px)" srcset="assets/stack-phone.svg"><img src="assets/stack.svg" width="100%" alt="The stack as a five-floor building. Agentic systems: background AI workers, second-model review, undo and human review. LLMs and RAG: Gemini, embeddings, BM25, rank fusion, reranking, citation checks. AI engineering: Python, scikit-learn, ONNX, Sentence Transformers, evaluation sets. Development: TypeScript, React, Next.js, Node.js, WebSockets, Yjs. Data and analytics: PostgreSQL, Supabase, Redis, MySQL, Pandas, Power BI."></picture>

<picture><source media="(max-width: 640px)" srcset="assets/journey-phone.svg"><img src="assets/journey.svg" width="100%" alt="From bridges to models. 2021, civil engineering at TCET Mumbai. 2023, growth and product operations at Team Innovation. 2024, product operations intern at Intervue. 2025, 7th in India at the MeitY product hackathon. 2026, AI at IIT Gandhinagar and founder of KNOT. The next span is open."></picture>

- **Intervue:** rebuilt onboarding, which cut operational workload by 66% and interview drop-offs by 40%.
- **Team Innovation:** grew reach to more than 25,000 customers.
- **Meesho DICE Challenge:** interviewed more than 15 stakeholders to trace an estimated 20% leak in sales value.
- **With a team:** [routing a bank's support inbox](https://github.com/OmRohamare/Phish_and_Chips) as product lead, and [deciding how far a hotel can oversell](https://github.com/OmRohamare/hotel-oversell).

<a href="mailto:pritam14chavhan@gmail.com"><picture><source media="(max-width: 640px)" srcset="assets/ground-phone.svg"><img src="assets/ground.svg" width="100%" alt="Bring me something heavy. I build AI that shows its evidence, and says when it doesn't know."></picture></a>

<p align="center">
  <a href="https://pritamchavhan.vercel.app"><img src="assets/links/portfolio.svg" height="40" alt="Break my bridge: my portfolio"></a>&nbsp;
  <a href="https://linkedin.com/in/pritam-chavhan-8581b6421"><img src="assets/links/linkedin.svg" height="40" alt="LinkedIn"></a>&nbsp;
  <a href="https://github.com/Pritam-chavhan?tab=repositories"><img src="assets/links/github.svg" height="40" alt="All repositories"></a>&nbsp;
  <a href="mailto:pritam14chavhan@gmail.com"><img src="assets/links/email.svg" height="40" alt="Email"></a>
</p>

<sub>The bridge at the top is really solved: 119 joints, 234 members, and <a href="scripts/truss.py">the direct stiffness method</a> for every position of the load.</sub>
