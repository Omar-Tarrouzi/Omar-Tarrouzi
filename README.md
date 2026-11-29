<!-- Generated from profile.yml. Edit that file and run python build.py. -->
<div align="center">
<img src="assets/header.svg" width="100%" alt="Omar Tarrouzi — AI &amp; Data Science · EMSI × Université Côte d’Azur"/>
<br/><br/>
<picture><source media="(prefers-color-scheme: dark)" srcset="assets/typewriter-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="assets/typewriter-light.svg"/><img src="assets/typewriter-dark.svg" width="90%" alt="Things I build"/></picture>
<br/><br/>
<a href="https://linkedin.com/in/omar-tarrouzi-20493b367"><img src="assets/buttons/button-1.svg" height="42" alt="LinkedIn"/></a> &nbsp; <a href="https://github.com/Omar-Tarrouzi/Omar-Tarrouzi/blob/main/cv/CV_Omar_Tarrouzi.pdf"><img src="assets/buttons/button-2.svg" height="42" alt="View my CV"/></a> &nbsp; <a href="https://omar-tarrouzi.github.io/Projet-IA-r-active-break-the-silence/"><img src="assets/buttons/button-3.svg" height="42" alt="Play ASCENT"/></a>
</div>

<div align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/titles/about-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="assets/titles/about-light.svg"/><img src="assets/titles/about-dark.svg" width="100%" alt="About me"/></picture></div>

- **Final-year AI & Data Science engineering student at EMSI**, pursuing the **Master IA2 double degree at Université Côte d’Azur**.
- At **Banque Centrale Populaire**, Yahya Sahnoun and I worked on a distributed data pipeline and savings-product eligibility scoring.
- I work across **data engineering, applied machine learning and AI applications**, including the APIs and interfaces around them.
- For my reactive AI course, I built **ASCENT**, a browser game driven by steering behaviours.
- Looking for a **Data & AI PFE internship in Casablanca**.

```python
class OmarTarrouzi:
    based_in = "Casablanca, Morocco"
    focus    = ["Data engineering", "Applied ML", "AI applications"]
    building = "GhostDesk · webcam input for Windows"
    open_to  = "PFE internship in Data & AI"
```

<div align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/titles/stack-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="assets/titles/stack-light.svg"/><img src="assets/titles/stack-dark.svg" width="100%" alt="Tech stack"/></picture></div>
<div align="center">
<img src="assets/stack/stack-1.svg" width="100%" alt="Data engineering — apachespark, apacheairflow, apachenifi, minio, postgresql, pandas"/>
<img src="assets/stack/stack-2.svg" width="100%" alt="Applied AI — python, scikitlearn, pytorch, langchain, langgraph, jupyter"/>
<img src="assets/stack/stack-3.svg" width="100%" alt="Apps &amp; APIs — fastapi, streamlit, javascript, react, flask"/>
<img src="assets/stack/stack-4.svg" width="100%" alt="Tools &amp; infra — docker, git, linux, github"/>
</div>

<div align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/titles/projects-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="assets/titles/projects-light.svg"/><img src="assets/titles/projects-dark.svg" width="100%" alt="Featured projects"/></picture></div>

<p align="center">
<a href="https://github.com/Omar-Tarrouzi/big-data-project"><img width="388" src="assets/cards/card-1.svg" alt="Savings eligibility — A BCP internship project with Yahya Sahnoun. Client records move through preparation, training and batch eligibility scoring."/></a>
<a href="https://github.com/Omar-Tarrouzi/Data-Pipeline-Hespress"><img width="388" src="assets/cards/card-2.svg" alt="Hespress news pipeline — Scraped news becomes Gold tables for authors, categories and publishing times, with a Streamlit interface."/></a>
</p>

<p align="center">
<a href="https://github.com/Omar-Tarrouzi/Medical-Agent"><img width="388" src="assets/cards/card-3.svg" alt="Medical Agent — A LangGraph supervisor routes a clinical-orientation prototype between diagnostic, physician-review and report nodes."/></a>
<a href="https://github.com/Omar-Tarrouzi/PFA-note--making-Pipeline-Automatis-de-Notes-de-Cours-par-Vision-Num-rique-et-LLM"><img width="388" src="assets/cards/card-4.svg" alt="SmartNotes — Course-note photos pass through a hybrid OCR and LLM pipeline to become LaTeX and PDF summaries."/></a>
</p>

<p align="center">
<a href="https://omar-tarrouzi.github.io/Projet-IA-r-active-break-the-silence/"><img width="388" src="assets/cards/card-5.svg" alt="ASCENT · Break the Silence — A browser game where steering behaviours make particles form weapons and scatter under sonic waves."/></a>
<a href="https://github.com/Omar-Tarrouzi/ghost-desk-projet-de-vision-artificielle"><img width="388" src="assets/cards/card-6.svg" alt="GhostDesk · in progress — In progress. Input contracts and tests cover 21 hand landmarks and key events for a Windows vision project."/></a>
</p>

<details>
<summary><strong>More projects</strong></summary>
<ul>
<li><a href="https://github.com/Omar-Tarrouzi/TP3">Tourist Guide API</a> · Suggests places to visit in a given city. · Java · JAX-RS · LangChain4j</li>
</ul>
</details>

<details>
<summary><strong>Lab notebook</strong> · how the projects work</summary>
<details>
<summary><strong>Savings eligibility</strong> · From client records to savings eligibility scores.</summary>
<table>
<tr><th align="left">Problem</th><td>Prepare client data and estimate savings-product eligibility.</td></tr>
<tr><th align="left">Approach</th><td>NiFi and MinIO support ingestion and storage. Airflow runs Spark jobs for dataset construction, cleaning, training and batch scoring.</td></tr>
<tr><th align="left">Result</th><td>The repository contains the scoring DAG, model-training jobs and batch-scoring scripts.</td></tr>
<tr><th align="left">Current setup</th><td>The scoring population path must be configured before the final Airflow task can run.</td></tr>
<tr><th align="left">Source</th><td><a href="https://github.com/Omar-Tarrouzi/big-data-project/blob/main/dags/pipeline_scoring_epargne_dag.py">Read the implementation</a></td></tr>
</table>
</details>
<details>
<summary><strong>Medical Agent</strong> · Make the handoff between agents and human review explicit.</summary>
<table>
<tr><th align="left">Problem</th><td>Coordinate a clinical-orientation prototype with a physician-review step.</td></tr>
<tr><th align="left">Approach</th><td>A LangGraph supervisor selects diagnostic_agent, physician_review or report_agent. Diagnostic tool calls return through a tools node.</td></tr>
<tr><th align="left">Result</th><td>The graph defines the routes and compiles with a local MemorySaver checkpointer outside LangGraph Studio.</td></tr>
<tr><th align="left">Scope</th><td>A course prototype. Clinical performance has not been measured in the repository.</td></tr>
<tr><th align="left">Source</th><td><a href="https://github.com/Omar-Tarrouzi/Medical-Agent/blob/main/backend/app/graph.py">Read the implementation</a></td></tr>
</table>
</details>
<details>
<summary><strong>SmartNotes</strong> · Start a PDF summary from a photograph of class notes.</summary>
<table>
<tr><th align="left">Problem</th><td>Turn photographs of course notes into organized study material.</td></tr>
<tr><th align="left">Approach</th><td>The /process-image endpoint runs a hybrid analysis pipeline, builds LaTeX and compiles the result as a PDF.</td></tr>
<tr><th align="left">Result</th><td>The API returns the generated PDF. Test images and PDF-building code are in the repository.</td></tr>
<tr><th align="left">Source</th><td><a href="https://github.com/Omar-Tarrouzi/PFA-note--making-Pipeline-Automatis-de-Notes-de-Cours-par-Vision-Num-rique-et-LLM/blob/main/Projet_notes_cours/src/bot_telegram.py">Read the implementation</a></td></tr>
</table>
</details>
</details>

<div align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/titles/activity-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="assets/titles/activity-light.svg"/><img src="assets/titles/activity-dark.svg" width="100%" alt="GitHub activity"/></picture></div>
<p align="center">
<a href="https://github.com/Omar-Tarrouzi?tab=repositories"><img height="165" src="https://github-readme-stats.vercel.app/api?username=Omar-Tarrouzi&amp;show_icons=true&amp;count_private=true&amp;include_all_commits=true&amp;hide_rank=true&amp;disable_animations=true&amp;hide_border=true&amp;bg_color=06111A&amp;title_color=3DFFB5&amp;icon_color=E3FFF5&amp;text_color=C6EDE2" alt="GitHub stats"/></a>
<a href="https://github.com/Omar-Tarrouzi?tab=repositories"><img height="165" src="https://github-readme-stats.vercel.app/api/top-langs/?username=Omar-Tarrouzi&amp;layout=compact&amp;langs_count=8&amp;hide=jupyter%20notebook&amp;disable_animations=true&amp;hide_border=true&amp;bg_color=06111A&amp;title_color=3DFFB5&amp;icon_color=E3FFF5&amp;text_color=C6EDE2" alt="Top languages"/></a>
</p>

[Browse all repositories](https://github.com/Omar-Tarrouzi?tab=repositories)

### Feed the network

<a href="https://github.com/Omar-Tarrouzi/Omar-Tarrouzi/issues/new?title=feed%3A%20add%20my%20neuron&body=Add%20my%20GitHub%20username%20to%20the%20community%20network."><img src="assets/community.svg" width="100%" alt="Community network built by visitors"/></a>

[Add your neuron](https://github.com/Omar-Tarrouzi/Omar-Tarrouzi/issues/new?title=feed%3A%20add%20my%20neuron&body=Add%20my%20GitHub%20username%20to%20the%20community%20network.)

Create the pre-filled GitHub issue to connect your username. The included workflow updates the image and closes the request.

<div align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/titles/ending-dark.svg"/><source media="(prefers-color-scheme: light)" srcset="assets/titles/ending-light.svg"/><img src="assets/titles/ending-dark.svg" width="100%" alt="One more thing"/></picture></div>

I built ASCENT for my reactive AI course. Try steering the guitar, charge a sonic wave, and break the swarm.

[Play ASCENT ↗](https://omar-tarrouzi.github.io/Projet-IA-r-active-break-the-silence/) · [Watch the guided demo](https://omar-tarrouzi.github.io/Projet-IA-r-active-break-the-silence/?demo=1)

<p align="center"><sub>Omar Tarrouzi · Casablanca</sub></p>
