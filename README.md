<picture><source media="(max-width: 640px)" srcset="assets/hero-phone.svg"><img src="assets/hero.svg" width="100%" alt="Pritam Chavhan. AI Engineer, GenAI developer and technical product builder, studying Agentic AI at IIT Gandhinagar. I build AI that shows its evidence, and says when it doesn't know."></picture>

<p align="center">
  <a href="https://pritamchavhan.vercel.app"><img src="assets/buttons/portfolio.svg" height="42" alt="Portfolio"></a>&nbsp;
  <a href="#featured-projects"><img src="assets/buttons/projects.svg" height="42" alt="Projects"></a>&nbsp;
  <a href="https://linkedin.com/in/pritam-chavhan-8581b6421"><img src="assets/buttons/linkedin.svg" height="42" alt="LinkedIn"></a>&nbsp;
  <a href="mailto:pritam14chavhan@gmail.com"><img src="assets/buttons/email.svg" height="42" alt="Email"></a>
</p>

## About me

I'm doing a full-time PG Diploma in AI-ML and Agentic AI Engineering at IIT Gandhinagar, after a B.Tech in civil engineering. I build AI products end to end: the retrieval, the checks around the model, the backend, and the screens people use.

I've also worked in product operations and analytics, so I start with the user's problem and the number that should move. Then I write the code. The part I care about most is what an AI product does when it's wrong or unsure.

## Featured projects

<a href="https://knot-tau.vercel.app"><picture><source media="(max-width: 640px)" srcset="assets/projects/knot-phone.svg"><img src="assets/projects/knot.svg" width="100%" alt="KNOT, live at IIT Gandhinagar. AI reads the campus inbox, finds the events and shows students who's going."></picture></a>

**The problem:** good campus events get buried in email, and students stay in because they don't know who else is going.

**What it does:** a language model reads campus mail and publishes the events it's confident about. Unclear ones wait for a person. Students see who's going, start their own plans, and chat once they connect. I founded it, designed it and wrote the code.

**Built with:** Next.js, TypeScript, PostgreSQL, Supabase

**[Open KNOT](https://knot-tau.vercel.app)** or **[read the case study](https://github.com/Pritam-chavhan/knot-showcase)**. The code is private because real students use it.

<br>

<a href="https://mirro-board.vercel.app"><picture><source media="(max-width: 640px)" srcset="assets/projects/mirro-phone.svg"><img src="assets/projects/mirro.svg" width="100%" alt="Mirro, live demo. A whiteboard for many people at once, with an AI facilitator that sorts the mess."></picture></a>

**The problem:** a team brainstorm ends as a wall of sticky notes that someone has to sort out later.

**What it does:** many people edit one board at the same time, even offline. An AI facilitator groups notes into themes, turns a sentence into an editable diagram, and drafts action items. Each result arrives as a normal edit, so anyone can take it back.

**Built with:** TypeScript, React, Node.js, WebSockets, Yjs, PostgreSQL, Redis, Gemini

**[Open Mirro](https://mirro-board.vercel.app)**, **[watch the 3-minute film](https://mirro-board.vercel.app/watch)** or **[read the code](https://github.com/Pritam-chavhan/mirro)**. The README lists what broke along the way and how I fixed it.

<details>
<summary><b>How it works</b></summary>
<br>

<picture><source media="(max-width: 640px)" srcset="assets/architecture/mirro-phone.svg"><img src="assets/architecture/mirro.svg" width="100%" alt="Browsers sync over websockets to two servers. Redis keeps the servers in step. Postgres stores the board and the AI job queue. A separate worker calls Gemini."></picture>

</details>

<br>

<a href="https://clause-finder.streamlit.app"><picture><source media="(max-width: 640px)" srcset="assets/projects/clause-finder-phone.svg"><img src="assets/projects/clause-finder.svg" width="100%" alt="Clause Finder, live prototype. Ask about building rules in plain words. Code checks every quote before you see it."></picture></a>

**The problem:** building rules are written for officials, and a chatbot that invents a rule is worse than no answer.

**What it does:** answers everyday questions about Gujarat's building regulations. Code checks every quote and number against the clause it cites, then a second model call checks that the clause fits the question. If either check fails, the AI's answer is withheld.

**Built with:** Python, BM25, MiniLM embeddings, rank fusion, Gemini, Streamlit, GitHub Actions

**[Ask it a question](https://clause-finder.streamlit.app)** or **[read the code](https://github.com/Pritam-chavhan/clause-finder)**. The right clause was in the top five for 84% of 19 held-out questions, against 63% for keyword search. It's a prototype, and the README reports the weak results too.

<details>
<summary><b>How it works</b></summary>
<br>

<picture><source media="(max-width: 640px)" srcset="assets/architecture/clause-finder-phone.svg"><img src="assets/architecture/clause-finder.svg" width="100%" alt="A question is matched to regulatory terms, searched by keyword and meaning, merged, and drafted by Gemini. Code checks the quotes, then a second model call reviews the answer. It either passes or is withheld."></picture>

</details>

<br>

<a href="https://github.com/Pritam-chavhan/MedRAG"><picture><source media="(max-width: 640px)" srcset="assets/projects/medrag-phone.svg"><img src="assets/projects/medrag.svg" width="100%" alt="MedRAG, a command-line tool. Searches 616 pages of clinical guidelines and cites the page it used."></picture></a>

**The problem:** a clinical guideline can run to hundreds of pages, and an answer without a page number can't be checked.

**What it does:** searches the WHO malaria and 2022 AHA/ACC/HFSA heart failure guidelines, reranks the best passages, and answers with the document and page. If the passages don't support an answer, it says so.

**Built with:** Python, Sentence Transformers, BM25, rank fusion, cross-encoder reranking, PyMuPDF, Gemini

**[Read the code](https://github.com/Pritam-chavhan/MedRAG)**. It found an expected page in the top five for all 13 test questions, a small set I made by hand. It's for learning, not medical advice.

<details>
<summary><b>How it works</b></summary>
<br>

<picture><source media="(max-width: 640px)" srcset="assets/architecture/medrag-phone.svg"><img src="assets/architecture/medrag.svg" width="100%" alt="Two PDFs become page text and 700-token chunks. A question gets a domain check, two searches, rank fusion and reranking, then a cited answer from Gemini or a statement that evidence is insufficient."></picture>

</details>

### Also built

| Project | My part |
|---|---|
| **[Support inbox triage](https://github.com/OmRohamare/Phish_and_Chips)** (team)<br>Sends a digital bank's messages to the right queue, or to a person | Product and field lead. Wrote the PRD, the error analysis, and the command-line tool with its tests |
| **[Hotel oversell buffer](https://github.com/OmRohamare/hotel-oversell)** (team)<br>Decides how many extra rooms a hotel can safely sell | Wrote the cost rule with its tests, and compared four methods by backtest |
| **[Retail promotions in SQL](https://github.com/Pritam-chavhan/retail-promotions-sql)**<br>Finds which of five promotions worked | 20 MySQL queries on 1,500 promotion events, with the findings written up |

## Technical skills

<picture><source media="(max-width: 640px)" srcset="assets/skills-phone.svg"><img src="assets/skills.svg" width="100%" alt="Languages: Python, TypeScript, JavaScript, SQL. Machine learning: scikit-learn, Hugging Face models, ONNX, NumPy. LLM engineering: Gemini API, structured output, grounding checks, evaluation sets. RAG and retrieval: embeddings, BM25, rank fusion, cross-encoder reranking. Agentic AI: background AI workers, second-model review, undo and human review. Backend and web: Node.js, Next.js, React, WebSockets, Yjs. Databases: PostgreSQL, Supabase, Redis, MySQL. Analytics and tools: Pandas, Power BI, Streamlit, GitHub Actions, Vercel."></picture>

## GitHub activity

<picture><source media="(max-width: 640px)" srcset="https://github.com/Pritam-chavhan/Pritam-chavhan/raw/output/activity-phone.svg"><img src="https://github.com/Pritam-chavhan/Pritam-chavhan/raw/output/activity.svg" width="100%" alt="My GitHub contributions as a grid that tilts back and grows into a city, with active days, busiest day and languages."></picture>

<sub>Drawn from live GitHub data twice a day by <a href="scripts/skyline.py">a script in this repo</a>.</sub>

## Experience and achievements

| Where | What I did |
|---|---|
| **Intervue**<br>Product operations intern | Rebuilt onboarding, which cut operational workload by 66% and interview drop-offs by 40% |
| **Team Innovation**<br>Growth and product operations associate | Grew reach to more than 25,000 customers with campaigns and partnerships |
| **Meesho DICE Challenge**<br>Competition, business track | Interviewed more than 15 stakeholders and traced an estimated 20% leak in sales value |
| **MeitY product hackathon**<br>Government of India | Ranked 7th nationally with a roadmap for a medical tourism platform |

## Connect with me

**[LinkedIn](https://linkedin.com/in/pritam-chavhan-8581b6421)**, **[GitHub](https://github.com/Pritam-chavhan?tab=repositories)**, **[portfolio](https://pritamchavhan.vercel.app)** or **[pritam14chavhan@gmail.com](mailto:pritam14chavhan@gmail.com)**
