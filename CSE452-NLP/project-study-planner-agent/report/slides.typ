// typst compile --root . report/slides.typ report/presentation.pdf
#let ink = rgb("#1a1a1a")
#let grey = luma(95)
#let blue = rgb("#1f4e8c")
#set document(title: "Study Planner Agent", author: "Ümmügülsün Türkmen")
#set page(width: 33.87cm, height: 19.05cm, margin: (x: 2.2cm, top: 1.5cm, bottom: 2.1cm),
  footer: text(13pt, fill: grey)[Ümmügülsün Türkmen, CSE452 #h(1fr) #context counter(page).display()])
#set text(font: "Helvetica Neue", size: 21pt, fill: ink, lang: "en")
#set par(leading: 0.6em, spacing: 0.8em)
#show raw: set text(font: "Menlo", size: 17.5pt)
#let title(t) = block(below: 1.1em, text(33pt, weight: "bold", t))
#let small(t) = text(17pt, fill: grey, t)
#set table(stroke: none, inset: (x: 0pt, y: 8pt))

#title[Study Planner Agent]
#v(-0.5em)
#text(21pt, fill: grey)[An MCP-based assistant for preparing the CSE452 exam]
#v(0.8em)
#grid(columns: (1fr, 1.35fr), column-gutter: 1.8cm,
  [*Two questions before the exam*
   #v(0.3em)
   Which topic am I really weak in?
   #v(0.1em)
   Does the rest fit into my time?
   #v(1em)
   *Why not a normal chatbot?*
   #v(0.3em)
   It does not know my course notes, my quiz scores or my free hours.],
  block(stroke: (left: 2.5pt + blue), inset: (left: 0.9cm, y: 4pt))[
   #small[You] \ My answers are 1 A, 2 A.
   #v(0.15em)
   #small[Agent] \ Score 50%. #text(fill: blue)[Searches the notes for the wrong question.]
   #v(0.6em)
   #small[You] \ Plan retrieval, transformers and rag for me. \ I have 2 days and 3 hours per day.
   #v(0.15em)
   #small[Agent] \ Needs 9 hours, only 6 are free. \ #text(fill: blue)[Plans again and leaves rag out.]])
#v(1fr)
#small[Runs on this laptop with Qwen3-4B. No API key, no internet.]

#pagebreak()
#title[How it works]
#let frame(body) = block(width: 100%, height: 10.4cm, stroke: 1.2pt + ink, inset: 0.7cm, align(top + left, body))
#grid(columns: (8.4cm, 4.6cm, 1fr), align: horizon,
  frame[*Agent* #h(1fr) #small[`agent.py`]
    #v(0.5em)
    #set text(20pt)
    #grid(columns: (1cm, 1fr), row-gutter: 0.8cm,
      [1], [Plan the request],
      [2], [Choose one tool],
      [3], [Read the result],
      [4], [Finished? \ #text(fill: blue)[No: back to 2] \ Yes: answer])],
  align(center)[#small[MCP over stdio] \ #v(0.1em) #raw("list_tools") \ #text(30pt, fill: blue)[→] \ #raw("call_tool") \ #text(30pt, fill: blue)[→] \ #small[result] \ #text(30pt, fill: blue)[←]],
  frame[*MCP server* #h(1fr) #small[`study_server.py`]
    #v(0.5em)
    #set text(18.5pt)
    #grid(columns: (auto, 1fr), column-gutter: 0.6cm, row-gutter: 0.95cm,
      `search_notes`, [finds notes (BM25)],
      `create_quiz`, [makes questions],
      `grade_quiz`, [score and weak topics],
      `create_study_plan`, [plan, or "does not fit"],
      `list_topics`, [topics and last scores])])
#v(1fr)
The code contains no tool order. Days, hours and quiz answers must come from the student; the agent is not allowed to guess them.

#pagebreak()
#title[The result decides the next step]
#set text(21pt)
#set table(inset: (x: 0pt, y: 11pt))
#table(columns: (1fr, 1fr, 1.25fr), align: left + top, column-gutter: 0.6cm,
  table.hline(stroke: 1.2pt),
  table.header[*Request*][*Result*][*Next step*],
  table.hline(stroke: 0.6pt),
  [Grade my quiz], [33%], text(fill: blue)[Search notes for the mistakes],
  [Grade my quiz], [100%], text(fill: blue)[Stop, suggest another topic],
  [Plan three topics], [8 hours needed, 6 free], text(fill: blue)[Plan again with two topics],
  [Quiz with ten questions], [Error: at most four], text(fill: blue)[Create four questions],
  table.hline(stroke: 1.2pt))
#v(1fr)
#grid(columns: (auto, 1fr), column-gutter: 1cm, align: horizon,
  text(54pt, weight: "bold")[7 of 8],
  [new requests solved, each tried once after the agent was finished. \
   #text(fill: grey)[In the failed one, the quiz came without the requested explanation.]])
#v(0.6fr)
