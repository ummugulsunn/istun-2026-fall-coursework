// typst compile --root . report/main.typ report/report.pdf
#let rows = json("../tests/results.json")
#let by(id) = rows.find(r => r.id == id)
#set document(title: "Study Planner Agent", author: "Ümmügülsün Türkmen")
#set page(paper: "a4", margin: (x: 2.2cm, top: 2cm, bottom: 1.9cm), numbering: "1")
#set text(font: "New Computer Modern", size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.58em, spacing: 0.58em, first-line-indent: 1.2em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.25em, below: 0.7em, text(12.5pt, it))
#show heading.where(level: 2): it => block(above: 1em, below: 0.6em, text(10.5pt, it))
#show raw: set text(font: "DejaVu Sans Mono", size: 8.6pt)
#show raw.where(block: true): it => block(width: 100%, inset: (left: 1.2em, y: 2pt), above: 0.8em, below: 0.8em, it)
#show figure.caption: set text(9.2pt)
#show figure: set block(above: 1.1em, below: 1.1em)
#show figure.where(kind: table): set figure.caption(position: top)
#show table: set par(justify: false, first-line-indent: 0pt)
#set table(stroke: none, inset: (x: 4pt, y: 2.6pt))
#let top = table.hline(stroke: 0.8pt)
#let mid = table.hline(stroke: 0.4pt)

#align(center)[
  #text(16pt, weight: "bold")[Study Planner Agent: an MCP-Based Assistant \ for Preparing the CSE452 Exam]
  #v(0.35em)
  Ümmügülsün Türkmen, 230611056 \
  CSE452 Natural Language Processing, December 2026
]
#v(0.4em)

= Problem and objective
In one semester CSE452 goes from TF-IDF to transformers, RAG and MCP, which is a lot to repeat before the exam. Two things are hard to judge alone: which topic is really weak, and whether the remaining topics still fit into the remaining days. A general chatbot does not help much here. It explains a topic from its own training data instead of the course notes, it has no record of earlier quiz results, and it will write a plan for any number of hours, even an impossible one.

The goal of this project is an agent that works on the course material itself. It can search the notes, ask quiz questions, grade the answers and calculate a study plan. What it does next should depend on what came back: a score of 33% has to lead to something different from a score of 100%, and a plan that does not fit has to be changed and not just reported.

= Architecture
The system consists of two processes. `main.py` starts the agent with the language model, and the agent's MCP client starts `study_server.py` as a child process. They only exchange MCP messages over stdio (@arch).

#let bx(w, body) = box(width: w, stroke: 0.6pt, inset: 5pt, align(center, text(9pt, body)))
#let ar(t) = box(width: 1.75cm, align(center, text(8pt)[#t \ #text(11pt)[$arrow.l.r.long$]]))
#figure(block[
  #set par(first-line-indent: 0pt)
  #grid(columns: 5, align: horizon,
    bx(4.3cm)[Agent loop and Qwen3-4B \ `agent.py`, `llm.py`], ar[function], bx(3.3cm)[MCP client \ `mcp_client.py`], ar[stdio], bx(4.5cm)[MCP server, 5 tools \ `study_server.py`])
  #v(2pt)
  #text(9pt)[request → plan → #box(stroke: (bottom: 0.5pt), outset: (bottom: 2pt))[choose a tool → MCP call → read the result] → complete? → answer \ #text(8pt)[(the underlined part repeats until nothing is left to do, at most 8 calls)]]
], kind: image, caption: [Processes (top) and the steps for one request (bottom).]) <arch>

No agent framework was used. The loop in `agent.py` is about 300 lines including the prompts, and it works like this. First the model writes a short plan of at most three steps. Then it sees the request, the plan and the tool descriptions, and either calls one tool or says that it is finished. Every call and its result is added to a `TaskState` object and to the conversation, so the next decision is made with the new result in view. Recent messages are also kept between requests, which is why a student can simply write "My answers are 1 A, 2 A" after a quiz. The plan is not binding. In test N4 the model planned to grade, list the topics and make a study plan; after a score of 33% it searched the notes instead and made no plan.

There is no tool order in the code. The system prompt does contain general advice, such as reviewing the notes when a topic is weak, and some results carry a hint. The model has to read these and make the call itself.

== When the agent stops
Before an answer is accepted, a second prompt compares the draft with the request and can send the agent back once. Three rules in the code also end the loop: the last result says that the student has to reply (a quiz, or missing information), the model repeats a call or gets the same result again, or eight calls are reached. In the other direction, a model that wants to stop right after a failed call is asked once whether another call could solve the problem.

== Values the model must not guess <guard>
Days, hours and quiz answers can only come from the student. The server marks these parameters in its JSON Schema:
```python
def create_study_plan(topics: list[str], days: Annotated[int, FROM_STUDENT], ...)
# FROM_STUDENT adds {"source": "student"} to the schema of the parameter
```
Before such a call is sent, the model must quote the words in which the student gave the value, and normal code checks that this quote exists in the student's messages. If it does not, the call is blocked and the agent asks. This was added because of the errors described in @errors.

= MCP server and tools
The server is written with the Python MCP SDK. Its data are short notes on seven course topics, divided into sections, and 28 multiple-choice questions, all prepared for this project. It never calls a language model, so the same answers and the same saved scores always give the same grade and the same plan.

#figure(table(columns: (auto, auto, 1fr), align: left,
  top, table.header[*Tool*][*Input*][*Result*], mid,
  [`list_topics`], [none], [all topics with difficulty, study hours and last score],
  [`search_notes`], [`query`], [the two best sections (BM25), or `no_match`],
  [`create_quiz`], [`topic`, `num_questions`], [questions and options, without the solutions],
  [`grade_quiz`], [`answers`], [score, correct answers, topics below 60%; the score is saved],
  [`create_study_plan`], [`topics`, `days`, `hours_per_day`], [a plan per day, or `infeasible` and the topics that would fit], top,
), caption: [Tools of the MCP server.]) <tools>

The tools share data through the saved scores. Retrieval, for example, normally needs two hours in a plan. After a failed quiz it needs three and is placed first, which can be seen in @demo.

The client calls `list_tools` at the start and passes the names, descriptions and schemas it receives to the model. The agent does not import anything from the server, so a sixth tool could be added there without touching the agent. Errors are part of the normal flow: a wrong topic, an answer such as "Z" or a quiz with ten questions makes the tool raise a `ToolError` whose text says what is allowed. The client turns this, and also a timeout or a lost connection, into a result with the status `error`, which the model reads like any other result.

= Technologies and language model
The model is Qwen3-4B in a 4-bit version, run locally with MLX on a MacBook with an M2 chip and 16 GB of memory. Decoding is greedy and the thinking mode is off. The rest is Python 3.13, MCP SDK 2.3.0 and `rich` for the terminal output. A local model needs no API key and no internet, and it is small enough for this laptop. The price is that it makes mistakes a larger model would probably not make, and a good part of the agent code exists because of them. Other models can be connected through an OpenAI-compatible address; this was only tried with one request.

= Tests and evaluation
The tools were first tested without a language model through a real MCP client (`test_server.py`, all checks pass). After that, complete requests were sent to the agent with `run_scenarios.py`. A script decides whether a run counts as successful. It looks at the tools that were called, their status and certain parts of the answer, and it uses simple text patterns to find scores, plans or questions in the answer when the matching tool was never used.

#let pick = ("T1","T2","T3a","T3b","T4","T5","T6","T7","T8","N1","N2","N3","N4","N5","N6","N7","N8")
#let toolcell(r) = if r.steps.len() == 0 [none] else {
  r.steps.map(s => {
    let st = s.result.at("status", default: "ok")
    raw(s.tool)
    if st != "ok" [ (#st.replace("_", " "))]
  }).join([, ])
}
#figure({ show raw: set text(size: 7.8pt)
  text(8.8pt, table(columns: (auto, 1.3fr, 1.2fr, auto, auto), align: (left, left, left, left, right), inset: (x: 3.5pt, y: 2.3pt),
  top, table.header[*Test*][*User request*][*Invoked tools*][*Result*][*Time*], mid,
  ..pick.map(id => {
    let r = by(id)
    (..if id == "N1" { (mid,) }, id, r.request, toolcell(r), if r.passed [Successful] else [*Unsuccessful*], [#calc.round(r.seconds) s])
  }).flatten(), top))},
  placement: auto, caption: [Test results. T1 to T8 were used while the agent was developed, N1 to N8 were written afterwards and run once.]) <results>

#let dev = rows.filter(r => not r.id.starts-with("N"))
#let fin = rows.filter(r => r.id.starts-with("N"))
@results lists the main requests. Besides T1 to T8 there were more requests of the same kinds, including a conversation over three turns; all of them are in `tests/results.json`. The final version solves all #dev.len() development requests. This number says little, because the agent was changed until they passed. The result to look at is the second group, where #fin.filter(r => r.passed).len() of #fin.len() new requests were solved.

== Decisions that depend on a result
T3a and T3b contain the same sentence with different quiz answers. With one correct answer out of three, the agent searches the notes for the two questions that were wrong. With three correct answers it stops after grading. In T4 the three topics need 8 hours, but 2 days with 3 hours give only 6, so the agent plans again without embeddings and says so. In T6 it asks for ten questions, learns from the error that four is the maximum, and creates four. @demo2 and @demo show two steps of one conversation.

== Errors on the way <errors>
The first version passed 5 of the 9 requests T1 to T8 (T8 only failed because the check was too strict). In T2 the explanation was missing from the final answer. The other mistakes are more interesting, because a correct server could not prevent them.

The first was invented input. After the 33% in T3a it called `create_study_plan` with `days: 5` and `hours_per_day: 2`, although nobody had mentioned days or hours. In a later version it even answered its own quiz: asked for one question on retrieval, it created the question, called `grade_quiz` with `"retrieval-1": "C"` and reported "Your score: 100%". These two cases led to the check in @guard and to the rule that a quiz ends the loop. The third mistake was giving up too early. In T4 the model passed the `infeasible` message on to the student, although the result already named the topics that would fit. Since then it is asked once more after a failed call.

The one failure in the second group, N3, is a side effect of this. The request was to explain chunking and then give a quiz. The model listed the topics and went straight to the quiz without searching the notes. The quiz rule then ended the loop, and the explanation was never written. The completion check should have caught this, but it is done by the same small model and accepted the answer. Comparing the finished steps with the plan would not have helped either, since the plan already had no search step. The request would have to be split into its parts before planning.

= Advantages and limitations
The main advantage is that the important numbers do not depend on the model. Scores, quiz questions and plans are computed or stored on the server, and the model only decides what to call and how to word the answer. Each step can be followed in the terminal, and the notes and scores stay on the laptop.

The wording is also where the weak points are. Asked for a quiz on computer vision, the agent listed the course topics but did not clearly say that this one is missing, and the script still counted it as successful. Asked about HyDE, it found the right section but expanded the abbreviation incorrectly. Answers are slow: half of the requests took more than #calc.round({ let s = rows.map(r => r.seconds).sorted(); (s.at(15) + s.at(16)) / 2 }) seconds, and T1 took #calc.round(by("T1").seconds). BM25 only finds sections that share words with the question, so a paraphrase can be missed; combining it with embeddings, as in the retrieval lecture, would be the next step. Finally, 28 questions are soon known by heart.

= Individual contribution
This is an individual project, so there are no other group members. Ümmügülsün Türkmen (230611056) is responsible for the topic, the server and its tools, the client and agent, the notes and questions, the tests, this report and the presentation.

#figure(image("figures/demo2.png", width: 78%), placement: none,
 caption: [A score of 50% is followed by a search for the question that was wrong.]) <demo2>
#figure(image("figures/demo3.png", width: 78%), placement: none,
 caption: [The next request in the same conversation: 9 hours do not fit into 6, so the agent plans again.]) <demo>

