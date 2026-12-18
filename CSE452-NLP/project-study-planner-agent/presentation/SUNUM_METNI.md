# CSE452 sunum metni (toplam 5 dakika)

Blackboard'a yüklenmez, sadece senin için.

## Dersten önce
1. Mac'i şarja tak, ağır uygulamaları kapat.
2. `DEMO_BASLAT.command` dosyasına çift tıkla, "Type your request" yazısını bekle. Yazıyı büyüt (Cmd +).
3. Sunum PDF'ini tam ekran aç (internet gerekmez). Claude'daki sunumu kullanacaksan internet gerekir. Ekran paylaşımını dene.

## Slayt 1 (35 sn)
> Hello, I am Ümmügülsün. My project is a Study Planner Agent for our own course.
> Before the exam I have two questions: which topic am I weak in, and does the rest fit into my time?
> A normal chatbot does not know my notes, my scores or my free hours.

(Sağdaki örneği göster)
> Here is an example. My score is fifty percent, so the agent searches the notes for my mistake.
> Then I ask for a plan. It does not fit, so the agent plans again.
> It runs on this laptop with Qwen three, four B (kuven tri, for bi), without internet.

## Slayt 2 (45 sn)
> On the left is the agent, on the right is my MCP server (em-si-pi sörvır). They are two separate programs.
> They talk with the MCP protocol over stdio (es-ti-di-ay-o).
> First the agent asks the server which tools it has. This is list tools.
> Then it makes a plan, chooses one tool, and reads the result.
> If the task is not finished, it repeats these steps and decides again.
> There is no tool order in the code. The model chooses.
> And it is not allowed to guess my days, my hours or my quiz answers.

## Slayt 3 (30 sn)
> This table shows the most important point: the result decides the next step.
> The first two rows are the same request. With thirty-three percent, the agent searches the notes. With one hundred percent, it stops.
> If a plan does not fit, it plans again. If a call fails, it corrects the call.
> At the end I tried twelve new requests, and ten were solved.
> Once it explained a topic that is not in my notes, and once it asked for the wrong missing value.
> Now I will show it live.

## Canlı demo (yaklaşık 2,5 dk)
Üç cevabın toplamı yaklaşık 1,5 dakika sürer. Beklerken aşağıdaki cümleleri söyle.

**1) Yaz:** `Give me a 2-question quiz about retrieval.`
> First it writes a plan. Then you see the MCP call, create quiz, and the result from the server.

**2) Yaz:** `My answers are 1 A, 2 A.`
(1. cevap bilerek yanlış, doğrusu C)
> My first answer is wrong, so the score is fifty percent. That is below sixty, so the topic is weak.
> Because of this result, the agent now searches the notes for my wrong answer.
> With a full score it would stop here. The next step depends on the result.

**3) Yaz:** `Plan retrieval, transformers and rag for me. I have 2 days and 3 hours per day.`
> The first plan is infeasible (infizıbıl). It needs nine hours, but I have only six.
> So the agent changes its decision and plans again with the topics that fit.
> Retrieval comes first, because I was weak in it.

**Kapanış:**
> So the same agent takes different paths, depending on the results. Thank you.

## Demo çalışmazsa
Raporun 4. ve 5. sayfasını aç: aynı konuşmanın ekran görüntüleri orada.

## Gelebilecek sorular
- **Where is the MCP protocol used?** In `agent/mcp_client.py`. It calls `list_tools` and `call_tool`. The agent never imports the server functions.
  (Server ayrı bir program; ajan tool'ları sadece MCP üzerinden görür.)
- **How does it select a tool?** The LLM gets the tool names, descriptions and JSON Schemas (ceysın skimas) and writes a tool call. My code sends it to the server.
- **How does it know that the task is finished?** A second LLM call checks the answer. After a quiz, the agent also asks itself if the request had another part. There are stopping rules and a limit of eight tool calls.
- **What is the state?** `TaskState`: the request, the plan, all steps with their results, and the status.
- **What happens when a tool fails?** The error comes back as a result. The agent can correct the call, as in the ten-question quiz test.
- **Is the search after a low score hard-coded?** No, there is no if-statement for it. The system prompt gives a guideline and the tool result has a hint. The LLM reads them and makes the call.
  (Dürüst cevap bu: talimat var ama sırayı kod değil model belirliyor.)
- **Why no LangChain?** I wanted to see and explain every decision. The loop is small enough to write directly.
- **How does the search work?** BM25 (bi-em twenti-fayv), from week ten. It uses term frequency, rarity and document length.
- **Is this RAG?** The search part is similar to agentic RAG (ecentik reg): retrieval is one tool that the agent can choose.
- **How did you test it?** I froze the code, wrote new requests, and ran them once. I used the failures to improve the next version. The last group had twelve new requests, and ten were solved. The first version solved nine of the same twelve.
  (Dürüst cevap: son grupta fark küçük, 9'a karşı 10. Rapor Tablo 3'te hepsi yazıyor.)
- **Which two requests failed?** One asked about diffusion models (difyujın modıls). The search found notes with similar words, and the model answered from its own knowledge. The other one had no number of days, but the agent asked for the hours.
- **How do you stop it from guessing my hours?** The model must quote my words, and normal code checks the quote. "Three days" cannot prove "three hours".
- **What is the main limitation?** The small model. It sometimes misses a part of a long request, and answers take 10 to 50 seconds.

## Kodu anlamak için (10 dakikalık okuma)
1. `server/study_server.py`: `@mcp.tool()` yazan 5 fonksiyon. Düz Python, LLM yok.
2. `agent/mcp_client.py`: server'ı başlatır, tool'ları keşfeder, çağırır.
3. `agent/agent.py` içinde `run()`: plan → tool seç → sonucu kaydet → yeniden karar ver → kontrol et → cevapla.
4. Aynı dosyada `_find_guessed()`: öğrencinin söylemediği gün, saat ya da cevabı uydurmayı engeller. Model öğrencinin sözünü alıntılar, kod da alıntının gerçek olduğunu kontrol eder.
