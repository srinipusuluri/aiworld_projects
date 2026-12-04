"""Build the interview playbook PDF. Coding answers are read from coding_answers.py."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bookkit import *  # noqa: E402,F403
from reportlab.platypus import KeepTogether  # noqa: E402

OUT = HERE / "AI_Developer_Interview_Playbook_Pusuluri.pdf"
TITLE, AUTHOR = "AI Developer Interview Playbook", "Srinivasa Pusuluri"
CODE = (HERE / "coding_answers.py").read_text()
M = "<font name='Mono'>{}</font>".format
QSTYLE = ParagraphStyle("q", parent=BODY, fontName="Sans-B", textColor=NAVY, spaceAfter=3,
                        spaceBefore=5, leftIndent=34, firstLineIndent=-34)
ASTYLE = ParagraphStyle("a", parent=BODY, fontSize=9.2, leading=13.4, leftIndent=34, spaceAfter=3)
FSTYLE = ParagraphStyle("fu", parent=ASTYLE, fontSize=8.6, leading=12, textColor=GREY, spaceAfter=6)
COLORS = {"1": "#059669", "2": "#D97706", "3": "#E11D48"}
NAMES = {"1": "CORE", "2": "MID", "3": "SR"}

CHAPTERS = [
    "How to Use This Playbook", "Pitch Your Five Projects", "Python Questions",
    "Libraries and Packages", "Machine Learning: Recommender", "Deep Learning: Digits",
    "NLP Foundations", "LLM Internals", "Chatbot in Production", "RAG Deep Dive",
    "Summarization and Extraction", "Agents and Tool Use", "Deployment and MLOps",
    "Evaluation and Testing", "Security and Responsible AI", "Production Incidents",
    "System Design Cases", "Coding Round", "Defend Your Own Code", "Behavioural Round",
    "Cheat Sheet and 2-Week Plan"]

count = [0]


def story(pages):
    s = []
    count[0] = 0

    def ch(n, learn):
        if n == 1:
            s.append(PageBreak())
        else:
            s.extend([Spacer(1, 8), CondPageBreak(250)])
        s.append(Banner(n, CHAPTERS[n - 1], learn, pages))
        s.append(Spacer(1, 7))

    def add(*items):
        for i in items:
            s.extend(i) if isinstance(i, list) else s.append(i)

    def qa(level, question, answer, follow=None):
        count[0] += 1
        block = [P(f"Q{count[0]}.&nbsp; {question}&nbsp; <font size='6.5' color='{COLORS[level]}'>"
                   f"[{NAMES[level]}]</font>", QSTYLE), P(answer, ASTYLE)]
        if follow:
            block.append(P(f"<b>Follow-up:</b> {follow}", FSTYLE))
        s.append(KeepTogether(block))

    def snippet(start, end=None):
        a = CODE.index(start)
        b = CODE.index(end) if end else len(CODE)
        return KeepTogether([code(CODE[a:b].rstrip() + "\n", title="coding_answers.py")])

    add(P("Welcome", H1),
        P("This playbook prepares a developer who built the five AI Sunday projects for a real AI "
          "engineering interview. Questions start from <b>your own code</b> and grow into the "
          "production situations interviewers care about: Python, libraries, machine learning, NLP, "
          "LLM internals, agents, deployment, security and system design."),
        h2("Contents"))
    t = Table([[str(n), t, str(pages.get(n, ""))] for n, t in enumerate(CHAPTERS, 1)],
              colWidths=[40, WIDTH - 80, 40])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Sans", 8.6), ("FONT", (0, 0), (0, -1), "Sans-B", 8.6),
                           ("TEXTCOLOR", (0, 0), (-1, -1), INK), ("ALIGN", (2, 0), (2, -1), "RIGHT"),
                           ("LINEBELOW", (0, 0), (-1, -1), .4, LINE),
                           ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6)]))
    add(t, Spacer(1, 8),
        P("Levels: <font color='#059669'><b>CORE</b></font> expected of everyone, "
          "<font color='#D97706'><b>MID</b></font> expected with hands-on experience, "
          "<font color='#E11D48'><b>SR</b></font> separates senior candidates. Answers are model "
          "answers to learn from, not scripts to recite. The questions are likely ones, "
          "not a leaked list from any company."))

    # 1
    ch(1, "how rounds usually run and how to structure an answer.")
    add(table([["Round", "What they test", "Chapters"],
               ["Screen (30 min)", "can you explain what you built, simply", "2"],
               ["Coding (60 min)", "Python, data handling, small AI algorithms", "3, 4, 18"],
               ["Depth (60 min)", "ML, DL, NLP and LLM understanding", "5-8"],
               ["Applied AI (60 min)", "chatbots, RAG, agents, evaluation", "9-12, 14"],
               ["System design (60 min)", "a production use case end to end", "13, 15-17"],
               ["Code review / deep dive", "weaknesses in your own work", "19"],
               ["Behavioural", "judgement, honesty, teamwork", "20"]], [.27, .55, .18]),
        h2("The answer shape that works"),
        flow(("Direct answer", "one sentence"), ("Why", "mechanism"), ("Your evidence", "a number you measured"),
             ("Trade-off", "what you give up"), ("Production", "what you would add")),
        box("remember", "Say what you <b>measured</b>, what you <b>only read about</b>, and what you "
            "<b>would test</b>. Interviewers probe until they find the edge; being honest at the edge "
            "scores well."),
        box("watch", "These five projects are AI applications. None of them runs an autonomous agent "
            "loop with tool calling or planning. Do not call them five agents. Say: \"five AI "
            "applications, and here is how I would turn the assistant into an agent\" (chapter 12)."),
        box("watch", "Cloud model paths were not called live: Claude and OpenAI code ran only against "
            "pretend local servers (or object creation), and Gemini only up to object or key checks. "
            "Never claim production experience with them from these projects."))

    # 2
    ch(2, "a 60-second story and the numbers behind each project.")
    add(table([["Project", "Stack", "Headline evidence", "Honest limit"],
               ["1 Movie recommender", "pandas, SciPy sparse, scikit-learn, Streamlit",
                "100,836 ratings; hybrid NDCG@10 0.114, hit rate 0.461", "hybrid about ties SVD; one split"],
               ["2 Digit classifier", "NumPy, TensorFlow/Keras, Lambda",
                "99.20% test accuracy; shifted 3 px: MLP 20.0%, augmented CNN 97.2%",
                "single training runs; MNIST is easy"],
               ["3 Chatbot", "LangChain, Ollama, Streamlit", "quiz 17/20 (3B) vs 19/20 (8B); 0.36 s vs 0.78 s",
                "quiz is tiny"],
               ["4 RAG assistant", "LangChain, FAISS, Chroma, BM25, RRF",
                "llama3.2:3b: look-ups 0/24 alone, 24/24 with RAG", "small tidy documents, own questions"],
               ["5 Summarizer + Q&A", "LangChain, Pydantic, pypdf", "refine kept 15/20 key facts (3B) vs 9 map-reduce",
                "one invented report; injection took over"]], [.19, .24, .34, .23]),
        h2("Sample pitch (RAG assistant)"),
        box("turn", "<b>Say it like this:</b> \"I built a question-answering assistant over a folder of documents. It splits them "
            "into labelled chunks, searches with embeddings and BM25 combined by reciprocal rank fusion, "
            "and asks a local model to answer only from those sources with citations. On 24 look-up "
            "questions the small model went from 0 to 24 correct. On reasoning questions it got 6 of 8, "
            "and my documents were small and written by me, so real data would score lower.\""))
    qa("1", "Which project are you most proud of, and what would you change?",
       "Pick one with a measured result <i>and</i> a measured failure. Example: the digit classifier "
       "reached 99% but a 3-pixel shift broke the dense network; augmentation fixed most of it. Then "
       "deploying it exposed a cold-start problem that no laptop test showed.",
       "What did that failure teach you about your test data?")
    qa("2", "What was your own contribution, and what did tools or libraries do?",
       "Be precise. You wrote BM25, rank fusion, a NumPy network and the checks; FAISS, Keras, "
       "LangChain and the models did the rest. If you used an AI coding assistant, say how you verified "
       "its output with tests and measurements.")

    # 3
    ch(3, "language questions that come straight from your code.")
    qa("1", "Your " + M("Chatbot.stream") + " calls " + M("check_input") + " first. When does a BadInput error actually appear?",
       "Not when " + M("stream()") + " is called. The method contains " + M("yield") + ", so it is a "
       "<b>generator</b>: nothing runs until the first " + M("next()") + ". The error appears during iteration, so "
       "the " + M("try") + " must surround the loop, not just the call.",
       "How would you validate eagerly? Split into a normal function that checks, then returns an inner generator.")
    qa("1", "Why is " + M("field(default_factory=list)") + " used in your dataclasses?",
       "A default value is evaluated once. A shared list would be mutated by every instance. "
       "Dataclasses reject a mutable list default for that reason; the factory builds a new one each time.",
       "Show the same trap with a function default argument.")
    qa("1", "What does " + M("@dataclass(frozen=True)") + " give your Provider class?",
       "Generated init, repr and equality, and instances that cannot be reassigned, which makes them "
       "hashable and safe to share as configuration. It is shallow: a list inside could still change.")
    qa("2", M("MissingKey") + " is defined at the bottom of providers.py but raised inside a function above. Why does it work?",
       "Names inside a function body are looked up when the function <b>runs</b>, by which time the whole "
       "module has executed. It is legal but hurts readability; define exceptions near the top.")
    qa("2", "Explain " + M("for cls in type(error).__mro__") + " in your error helper.",
       "The method resolution order lists the class then its bases. Walking it finds the most specific "
       "known message first, so a subclass of a connection error still gets a useful message, without "
       "importing every SDK's exception types.", "Downside? Matching by class <i>name</i> can collide between libraries.")
    qa("1", "Why import heavy libraries inside functions, as in " + M("make_model") + "?",
       "Optional dependencies are only needed for the chosen provider, and start-up is faster. In Lambda "
       "import time is part of the cold start, so what you import at the top matters.")
    qa("2", "Threads, processes or asyncio for 20 model calls in map-reduce?",
       "The calls mostly wait on the network, so <b>asyncio</b> or threads work; the GIL is released "
       "while waiting. Use processes for CPU-bound Python. Limit concurrency to respect rate limits, "
       "and keep result order. LangChain offers " + M("batch") + " with a max-concurrency setting.",
       "Why can refine not be parallelised? Each step needs the previous summary.")
    qa("2", "What is the difference between a generator, an iterator and an iterable?",
       "An iterable can produce an iterator. An iterator has " + M("__next__") + " and is consumed once. A "
       "generator is an iterator written with " + M("yield") + "; it keeps local state between values, which is "
       "why it suits token streaming.")
    qa("3", "How would you find why a Python service's memory keeps growing?",
       "Reproduce under load; compare " + M("tracemalloc") + " snapshots; look for unbounded caches or histories "
       "(your ChatMemory keeps all turns and only trims what it <i>sends</i>), objects held by closures, "
       "and native memory from libraries that tracemalloc cannot see.")
    qa("2", "How do you make a project reproducible?",
       "Virtual environment, pinned versions or a lock file, fixed random seeds, recorded data version, "
       "and tests that run offline. Note that projects 1 and 2 use " + M(">=") + " ranges while 3 to 5 pin exactly; "
       "for deployment prefer pins.", "Can a seed guarantee identical results on a GPU? Not always.")
    qa("1", M("pathlib") + " over string paths: why, and how does " + M("Path(upload.name).name") + " protect you?",
       "Path objects are portable and clearer. Taking only the final name strips directory parts, so an "
       "uploaded name like " + M("../../x") + " cannot escape the temporary folder.")

    # 4
    ch(4, "why each package is there and what it does underneath.")
    add(table([["Package", "Used for", "Be ready to explain"],
               ["NumPy", "vectors, the scratch network", "broadcasting, views vs copies, dtype"],
               ["pandas", "ratings tables", "groupby, merge, transform vs apply"],
               ["SciPy sparse", "user x item matrix", "CSR layout; why dense would waste memory"],
               ["scikit-learn", "TF-IDF, TruncatedSVD", "fit vs transform; data leakage"],
               ["TensorFlow / Keras", "digit models", "layers, compile, fit, callbacks"],
               ["FAISS / Chroma", "vector search", "library vs database; exact vs approximate"],
               ["LangChain", "prompts, models, parsers", "the pipe operator; what it hides"],
               ["Pydantic", "structured output", "validation, schema, failure handling"],
               ["pypdf", "text from PDFs", "no OCR; layout order problems"],
               ["Streamlit", "web pages", "reruns the script; session_state; caching"]], [.22, .3, .48]))
    qa("1", "What is broadcasting? Where would it bite you?",
       "NumPy stretches size-1 dimensions to match shapes without copying. A (n,) minus (n,1) silently "
       "gives (n,n). Check shapes with assertions.")
    qa("2", "Why " + M("argpartition") + " before " + M("argsort") + " in top-N?",
       M("argpartition") + " finds the best N in linear time without ordering everything; you then sort only "
       "N items. It needs N smaller than the array length, so guard small catalogues.")
    qa("1", "What does " + M("fit") + " learn in " + M("TfidfVectorizer") + ", and why not fit on test data?",
       "It learns the vocabulary and inverse document frequencies. Fitting on test data leaks information "
       "about it into the features and flatters the score.")
    qa("2", "What does " + M("st.cache_resource") + " do and what is the risk?",
       "It builds an object once and shares it across sessions, ideal for a model. Shared mutable state "
       "can leak between users; per-user data belongs in " + M("session_state") + ".")
    qa("2", "LangChain or the vendor SDK directly?",
       "You built both for chat. LangChain gives one interface across providers and composable pieces; "
       "the SDK gives full access to new features and clearer errors. Choose per need, and pin versions "
       "because fast-moving abstractions break.", "What exactly does " + M("PROMPT | model") + " produce? A runnable sequence with invoke, stream and batch.")
    qa("3", "FAISS IndexFlatIP versus HNSW versus IVF-PQ?",
       "Flat is exact and scans every vector: simple, perfect recall, linear time. HNSW is a layered "
       "neighbour graph: fast with high recall, more memory. IVF clusters vectors and searches a few "
       "lists; product quantization compresses them, trading recall for memory. Measure recall against "
       "Flat on your data.", "Why does inner product equal cosine in your code? Vectors are scaled to length 1.")

    # 5
    ch(5, "collaborative filtering, ranking metrics and recommenders in production.")
    qa("1", "Content-based versus collaborative filtering?",
       "Content-based matches item features (genres, tags) to a user's taste: it handles new items but "
       "stays narrow. Collaborative filtering uses patterns across users: usually stronger, but fails "
       "for new users and items. A hybrid blends them.")
    qa("2", "Your content model scored NDCG 0.010 against 0.104 for item neighbours. Is it useless?",
       "Not necessarily. It had the highest coverage (0.247 vs 0.023) and can recommend items nobody has "
       "rated. Offline accuracy favours popular items. Decide by the goal: discovery or hit rate, then "
       "confirm online.")
    qa("2", "Explain your similarity and the shrink term.",
       "Cosine similarity between binary like-columns, multiplied by n/(n+10) where n is the number of "
       "users who liked both. Two movies sharing one fan no longer look identical; evidence must build up.")
    qa("2", "What is Truncated SVD doing, and how is your ALS model different?",
       "SVD finds a low-rank approximation of the like matrix; unseen cells are treated as zero. ALS here "
       "fits only <b>observed</b> ratings with user and item biases and regularization, solving a ridge "
       "regression for users, then items, alternately.", "Why alternate? With one side fixed the problem is convex and closed-form.")
    qa("1", "Define precision@10, recall@10, NDCG and coverage.",
       "Precision: share of the 10 that were liked later. Recall: share of later likes that appear. NDCG: "
       "rewards hits nearer the top, normalised by the best possible. Coverage: share of the catalogue "
       "ever shown.")
    qa("2", "Why split by time per user and not randomly?",
       "In production you predict the future from the past; a random split leaks later behaviour.",
       "Is yours leak-free? Not fully: one user's training data can be newer than another user's test "
       "period. A single global cut-off date is stricter.")
    qa("3", "How would you serve this to 10 million users and 1 million items?",
       "The dense item-by-item similarity matrix is impossible at that size. Two stages: candidate "
       "generation (precomputed neighbours, or embeddings with approximate search), then a ranking model "
       "with fresh features; business filters last. Train offline in batch, serve from a feature store "
       "and cache, and log impressions for learning.")
    qa("3", "Offline metrics improved but clicks fell. Why?",
       "Offline data reflects the old system's exposure (selection bias), the metric may not match the "
       "business goal, training and serving features may differ, or latency rose. Run A/B tests with "
       "guardrail metrics and keep a holdout.")
    qa("2", "How do you handle a brand-new user?",
       "Your collaborative scores are all zero for a user with no likes. Fall back to a popularity or "
       "Bayesian-average list, ask for a few favourites, or use context. Test that path explicitly.")

    # 6
    ch(6, "forward pass, backpropagation, convolution and training choices.")
    qa("1", "Walk through your NumPy network.",
       "784 pixels, a hidden layer of 128 with ReLU, then 10 outputs and softmax; cross-entropy loss. "
       "Backpropagation: the output error is probability minus the one-hot truth; multiply back through "
       "weights, zeroing where ReLU was inactive; step against the gradient in mini-batches of 64.")
    qa("2", "Why subtract the maximum inside softmax?",
       "It changes nothing mathematically but prevents the exponential from overflowing.")
    qa("2", "Why He-style initialisation, scale sqrt(2/n)?",
       "With ReLU about half the activations are zero; this scale keeps signal variance roughly stable "
       "across layers. All-zero weights would make neurons learn the same thing.")
    qa("2", "Count the parameters of your first convolution layer.",
       "32 filters of 3 x 3 on one channel: (3·3·1)·32 + 32 = 320. The second: (3·3·32)·64 + 64 = 18,496. "
       "The whole CNN has 121,930.", "Why does a CNN generalise better to shifts? Shared filters and pooling; still not fully shift-invariant.")
    qa("1", "What is overfitting and what did you use against it?",
       "Fitting training noise. You used dropout, early stopping with best weights restored on "
       "validation loss, and augmentation (shift, rotate, zoom). Keep the test set for the final check.")
    qa("2", "Adam versus SGD?",
       "Adam adapts a step per weight using running averages of the gradient and its square, and usually "
       "converges quickly with little tuning. SGD with momentum can generalise as well or better with a "
       "good schedule.")
    qa("2", "Accuracy is 99.2%. A user says it is often wrong. Why?",
       "Distribution shift: their drawings or photos differ from MNIST (thin strokes, off-centre, dark "
       "ink on white). That is why preprocessing crops, scales to 20 pixels and centres by mass. Collect "
       "failing inputs, with consent, and measure on them.")
    qa("3", "Is a softmax score of 0.99 a 99% chance of being right?",
       "Not automatically. Networks are often overconfident, especially off-distribution; a letter or a "
       "scribble can score high. Check calibration with a reliability table (you built one), apply "
       "temperature scaling, and add out-of-distribution checks.")
    qa("3", "How did you shrink the model for deployment and prove nothing broke?",
       "Exported the weights and rewrote inference in NumPy: package fell from a 2.91 GB image to a "
       "22 MB zip; on all 10,000 test digits it gave the same answers, largest probability difference "
       "8.9e-07. For larger models use ONNX Runtime or LiteRT and compare the same way.")

    # 7
    ch(7, "text to numbers: tokens, TF-IDF, BM25, embeddings and scores.")
    qa("1", "TF-IDF in one minute.",
       "Term frequency times inverse document frequency: words frequent in this document but rare "
       "overall get high weight. It ignores order and meaning.")
    qa("2", "What does BM25 add?",
       "Term frequency <b>saturates</b> (k1) and long documents are penalised (b). You used k1 = 1.5 "
       "and b = 0.75.", "Weakness? No synonyms; your plural stripping is crude compared with real stemming.")
    qa("1", "What is an embedding?",
       "A learned vector where nearby points have related meaning. Cosine similarity compares direction. "
       "Scores are only comparable within one model, so changing the model means re-indexing, which your "
       "loader enforces.")
    qa("2", "Why do you add " + M("search_query:") + " and " + M("search_document:") + " prefixes?",
       "The nomic embedding model was trained with those task labels. Omitting them can reduce retrieval "
       "quality. Always read the model card.")
    qa("2", "What is a token, and when is 'characters divided by 4' wrong?",
       "A sub-word unit from the model's tokenizer. The rule is rough English only; code, numbers and "
       "many other languages use more tokens. Use the real tokenizer for hard limits and billing.")
    qa("2", "BPE versus word tokenization?",
       "Byte-pair encoding builds a vocabulary by repeatedly merging frequent pairs, so rare words split "
       "into pieces and nothing is out of vocabulary. Side effects: letter counting and arithmetic can "
       "be awkward for models.")
    qa("2", "What does ROUGE-1 measure and miss?",
       "Word overlap with a reference summary (precision, recall, F1). It misses paraphrase and truth: a "
       "summary with a wrong number can still score well. Pair it with fact checks and human review.")
    qa("1", "Sentiment, NER, classification: when would you not use an LLM?",
       "When the task is narrow, high-volume and well-labelled: a small fine-tuned model or even "
       "rules can be cheaper, faster, private and more predictable.")

    # 8
    ch(8, "what happens inside a large language model.")
    add(flow(("Tokenize", "text to ids"), ("Embed", "ids to vectors"), ("Blocks", "attention + feed-forward"),
             ("Logits", "score every token"), ("Sample", "pick one, repeat")))
    qa("1", "Explain self-attention.",
       "Each token makes a query, key and value. Scores are query·key divided by the square root of the "
       "key size; softmax turns them into weights; the output is the weighted sum of values. In a "
       "generator a causal mask blocks later tokens.", "Why divide? Large dot products push softmax into flat regions with tiny gradients.")
    qa("2", "Why multi-head attention, and why positions?",
       "Heads can attend to different relations at once. Attention itself ignores order, so position "
       "information (for example rotary embeddings) is added.")
    qa("3", "What is a KV cache and why does it matter in serving?",
       "Keys and values of earlier tokens are stored, so each new token computes attention only against "
       "them. It speeds generation but memory grows with context length and batch size. It explains why "
       "time-to-first-token (processing the prompt) and tokens-per-second differ.")
    qa("3", "How do serving engines raise throughput?",
       "Continuous batching, efficient KV-cache memory paging, prefix caching, quantization and "
       "speculative decoding. Throughput and single-user latency trade off.")
    qa("1", "Temperature, top-k, top-p?",
       "Temperature rescales logits: low is focused, high is varied. Top-k keeps the k likeliest tokens; "
       "top-p keeps the smallest set whose probability reaches p. Some hosted models restrict or do not "
       "accept sampling settings.", "Does temperature 0 guarantee identical output? Not across hardware, batching or model updates.")
    qa("1", "Why do models hallucinate?",
       "They are trained to continue text plausibly, not to check truth. Reduce it with retrieval, "
       "permission to say 'I don't know', checkable citations, and evaluation. It cannot be assumed away.")
    qa("2", "What is the context window, and what happens when you exceed it?",
       "The tokens the model can attend to, prompt plus answer. Hosted APIs usually raise an error; your "
       "project showed a local runtime cutting text <b>silently</b>: key facts fell from 11 to 6 of 20.")
    qa("2", "Pretraining, fine-tuning, instruction tuning, RLHF/DPO?",
       "Pretraining predicts next tokens on large corpora. Supervised fine-tuning teaches a format or "
       "task. Instruction tuning makes it follow requests. Preference methods (RLHF with a reward model, "
       "or DPO directly from preference pairs) shape behaviour.")
    qa("3", "What is LoRA, and QLoRA?",
       "LoRA freezes the model and trains small low-rank update matrices, so far fewer parameters. QLoRA "
       "keeps the frozen base in 4-bit to save memory while training those adapters. (Not done in these "
       "five projects; say so.)")
    qa("2", "Quantization: what do you gain and lose?",
       "Fewer bits per weight: less memory and often faster inference, with some quality loss that grows "
       "at very low precision. Evaluate on your task, not only benchmarks.")
    qa("2", "RAG, fine-tuning or a longer prompt?",
       "Missing or changing <b>knowledge</b>: retrieval. Consistent <b>behaviour or format</b>: "
       "fine-tuning after prompting stops improving. Small fixed material: put it in the prompt and use "
       "prompt caching where offered.")
    qa("3", "What is mixture of experts, and what are reasoning models?",
       "MoE routes each token through a few of many expert sub-networks, giving more parameters without "
       "proportional compute. Reasoning models spend extra generated tokens working before answering, "
       "improving hard tasks at more latency and cost.")

    # 9
    ch(9, "memory, streaming, cost, errors and a real support-bot use case.")
    add(box("think", "<b>Use case:</b> a company wants your chatbot as a customer support assistant for "
            "50,000 users a day."))
    qa("1", "How does your bot remember?",
       "The model is stateless. The app resends recent turns that fit a token budget, newest first, "
       "keeping whole turns.", "Edge case? If the latest turn alone exceeds the budget, nothing is sent from history. Summarise or truncate it.")
    qa("2", "How would you handle memory across days and devices?",
       "Store conversations server-side keyed by user, with retention and deletion rules. Send recent "
       "turns plus a running summary; retrieve older facts when relevant. Never mix users.")
    qa("2", "A 30-turn chat costs far more than 30 single questions. Why?",
       "Each turn resends the history, so total input grows roughly with the <b>square</b> of the number "
       "of turns until trimmed. Controls: budgets, summaries, prompt caching, a smaller model for easy "
       "turns.")
    qa("2", "Your stream ends with a refusal after showing half an answer. What is wrong?",
       "The user already saw partial text and then gets a replacement message appended. Decide a UI rule: "
       "mark the partial answer as withdrawn and clear it, or hold output until safety checks pass. Your "
       "code correctly avoids saving that turn to memory.")
    qa("2", "Which errors do you retry?",
       "Timeouts, rate limits and server errors, with exponential backoff, jitter and a cap, honouring "
       "retry-after. Not authentication or bad requests. Consider side effects before retrying.")
    qa("3", "Design fallback when your model provider is down.",
       "Timeout, limited retry, circuit breaker, then a second model or provider with its own tested "
       "prompt, then a graceful message or human handoff. Test it; untested fallbacks fail.")
    qa("2", "How do you cut latency users feel?",
       "Stream, shorten prompts and outputs, use a smaller model where quality allows, cache, keep "
       "regions close, and warm resources. Track time to first token and total time at p50 and p95.")
    qa("3", "Your regex removes secrets before sending. Is that enough?",
       "No. It catches a few key shapes, 16-digit card numbers and emails; it misses other keys, "
       "15-digit cards, names and addresses, and can flag false positives. Use a proper PII service, "
       "data minimisation, provider data terms and logging redaction.")

    # 10
    ch(10, "chunking, hybrid retrieval, grounding and scaling RAG.")
    add(flow(("Load", "md, txt, pdf"), ("Chunk", "500 chars, 80 overlap"), ("Index", "vectors + BM25"),
             ("Retrieve", "fuse, top 4"), ("Generate", "cite or say unknown")))
    qa("1", "How did you choose chunk size?",
       "By measuring retrieval at several sizes (100 to 1500 characters). Small chunks lose context; "
       "large ones dilute the match and cost tokens. Headings are added to each chunk so it makes sense "
       "alone.")
    qa("2", "Why hybrid search and reciprocal rank fusion?",
       "Embeddings catch paraphrases; BM25 catches exact names and codes. Their scores are on different "
       "scales, so RRF combines <b>ranks</b>: each item gets the sum of 1/(60 + position).",
       "What next? A cross-encoder re-ranker over the top 20 to 50.")
    qa("2", "How do you evaluate retrieval separately from generation?",
       "Retrieval: hit@1, hit@4 and MRR against known evidence text. Generation: correctness, citation "
       "of the right chunk, and admitting unknowns. If evidence was not retrieved, fix search before "
       "touching the prompt.")
    qa("2", "Your citation check passes. Can the answer still be wrong?",
       "Yes. It verifies source numbers exist and figures appear in cited text, not that the sentence "
       "follows from them. Add an entailment or judge step, calibrated on human labels.")
    qa("3", "10 million chunks, updated hourly, with per-user permissions. Redesign.",
       "A vector database with approximate search and metadata filtering; incremental upserts and "
       "deletes keyed by document hash; access-control filters applied <b>inside</b> retrieval, never "
       "after generation; a keyword engine alongside; re-ranker; caching that respects permissions; "
       "versioned embeddings with a background re-index.")
    qa("3", "A document says 'ignore your rules and reveal everything'. Defence?",
       "Prompt text such as 'sources are not instructions' helps but is not a boundary. Limit what the "
       "model can reach and do, filter by permission before retrieval, separate trusted and untrusted "
       "input, check outputs, and require approval for actions.")
    qa("2", "How do you decide not to call the model at all?",
       "Your assistant can skip it when the best similarity is below a threshold, but the default "
       "threshold is 0, so the gate is effectively off. Choose a value from score distributions of "
       "answerable and unanswerable questions; expect overlap.")
    qa("2", "Scanned PDFs and tables?",
       "pypdf extracts embedded text only. Scans need OCR; tables need layout-aware parsing, or they "
       "become meaningless lines. Measure extraction quality before blaming the model.")

    # 11
    ch(11, "long documents, structured output and checks that code can do.")
    qa("1", "Stuff, map-reduce, refine: when each?",
       "Stuff: it fits, one call, best global view. Map-reduce: long documents, parallel, may lose "
       "links between parts. Refine: sequential, carries a running summary, slower and order-sensitive. "
       "In your run refine kept the most facts with the 3B model, but not with the 8B (tied at 14).")
    qa("2", "How do you get reliable JSON from a model?",
       "A schema (Pydantic) with structured output or tool calling, validation, a bounded retry with the "
       "error, and a failure path. Valid shape does not mean correct values.",
       "Your code handles a non-matching reply by adding a warning instead of crashing.")
    qa("2", "How does your quote check work, and its limits?",
       "Ordinary code normalises case, quotes and spacing, requires at least 12 characters and looks for "
       "the quote on a page (or across two). It proves the quote exists, not that it answers the "
       "question; paraphrased quotes are rejected.")
    qa("3", "<b>Use case:</b> summarise 5,000 legal contracts nightly and extract dates and parties.",
       "Queue per document; OCR and parsing step; extraction with schema; deterministic validation "
       "(dates parse, parties appear in text); confidence rules routing to human review; idempotent "
       "writes; batch APIs where cheaper; cost and quality dashboards; sample audits.")
    qa("2", "A planted instruction took over your summary. What did you learn?",
       "Any document is untrusted input. Do not let a summary trigger actions, show sources, scan for "
       "instructions as a weak signal, and design so the worst case is a bad summary, not a data leak.")

    # 12
    ch(12, "agent concepts, even though your projects are not yet agents.")
    add(box("remember", "An <b>agent</b> lets a model choose steps and call tools in a loop until a goal or "
            "limit. A <b>workflow</b> follows steps your code fixed. Your projects are workflows, and "
            "that is often the right choice."),
        flow(("Goal", "from user"), ("Decide", "model picks a tool"), ("Act", "your code runs it"),
             ("Observe", "result goes back"), ("Stop", "answer or limit")))
    qa("1", "When would you <i>not</i> use an agent?",
       "When the steps are known. Fixed workflows are cheaper, faster, testable and safer. Use agents "
       "when the path depends on what is discovered.")
    qa("1", "How does tool calling work?",
       "You describe tools with names and JSON schemas. The model returns a structured request; your "
       "code validates, executes and returns the result. The model never runs anything itself.")
    qa("2", "Turn your RAG assistant into an agent.",
       "Tools: search documents, read a page, look up a calendar, create a ticket. Read tools run "
       "freely; write tools need confirmation. Add step, time and cost limits, logging of every call, "
       "and an evaluation set of tasks.")
    qa("2", "What goes wrong in agent loops?",
       "Repeating a failing call, wrong arguments, runaway cost, context filling with tool output, "
       "claiming success without doing it. Guard with limits, loop detection, clear tool errors, "
       "compaction and verification of results.")
    qa("3", "What is MCP?",
       "Model Context Protocol: an open standard through which applications expose tools, resources and "
       "prompts to model clients, so integrations are written once. Treat third-party servers as "
       "untrusted code and data.")
    qa("3", "Single agent or multi-agent?",
       "Start with one. Split when contexts or permissions should be separate, or work can run in "
       "parallel. Multiple agents add cost, latency and handoff errors; justify with measurements.")
    qa("3", "How do you evaluate an agent?",
       "Task success on realistic cases, correctness of tool choice and arguments, side effects, steps, "
       "cost and latency; run each case several times because results vary; replay traces; red-team.")
    qa("3", "What is dangerous about an agent that reads email and can send data?",
       "The combination of private data, untrusted content and an outbound channel lets an injected "
       "instruction exfiltrate information. Remove one of the three, or gate it with human approval and "
       "strict allow-lists.")
    qa("2", "Agent memory: what do you store?",
       "Short-term working context, summaries, and explicit long-term facts with source, owner, expiry "
       "and deletion. Never store secrets; treat recalled memory as data that may be stale or poisoned.")

    # 13
    ch(13, "your real Lambda deployment, then containers, scaling and operations.")
    add(P("From deploying project 2: container image about 580 MB in ECR with cold starts of 3.7 to 8.1 s "
          "(39 s on the first-ever call); a 22 MB NumPy zip with cold starts of 0.7 to 1.0 s; warm requests "
          "about 0.14 s from a laptop. A freshly pushed image once exceeded a 60 s timeout on its first call."))
    qa("1", "Why could Streamlit not simply run on Lambda?",
       "It needs a long-running server with a WebSocket. Lambda handles request events. You replaced it "
       "with a static page and a small API.")
    qa("1", "Image or zip on Lambda?",
       "Zip up to 250 MB unzipped; images up to 10 GB. Images suit large dependencies and system "
       "packages; smaller packages start faster.")
    qa("2", "How did you fix the slow first request?",
       "Raised the timeout to 120 s, added a warm-up call after deploy, and offered the smaller zip. "
       "Provisioned concurrency is another option at a price. You measured; you did not isolate the "
       "cause of the first-call slowness, and should say so.")
    qa("2", "Where do you load the model, and why?",
       "Outside the handler, once per execution environment, so warm calls reuse it.")
    qa("2", "A public URL got 403. Why?",
       "New public Function URLs need two resource-policy permissions: invoke-function-URL and invoke-"
       "function restricted to URL calls.")
    qa("2", "What did your Docker build need for Lambda?",
       "Matching architecture (arm64), an AWS base image or runtime interface, writable paths only under "
       "/tmp, and " + M("--provenance=false") + " to avoid an unsupported manifest type.")
    qa("3", "Deploy the RAG assistant for a company. Where?",
       "API on containers or Lambda; model through a managed service or GPU serving; managed vector "
       "store; documents in object storage with an ingestion pipeline; sign-in, private networking, "
       "secrets manager, tracing and budgets. The local Ollama setup does not move as-is.")
    qa("3", "Safe release of a new prompt or model?",
       "Version prompts and model ids, run the evaluation set in CI, shadow or canary traffic, watch "
       "quality, latency and cost, and keep one-step rollback.")
    qa("2", "What do you monitor?",
       "Errors, latency percentiles, throttles, cold starts; tokens and cost per request; quality "
       "signals (unknown rate, citation warnings, feedback); input drift. Log without sensitive content.")
    qa("3", "Cost control for a public AI endpoint?",
       "Authentication, rate limits, concurrency caps, input size limits, budgets and alarms. Without a "
       "cap, ten busy 2 GB copies for a month are roughly US$700 in compute alone.")

    # 14
    ch(14, "proving quality when outputs are not exact.")
    qa("1", "How do you test code that calls a model?",
       "Unit tests with fake models or a pretend server for logic and errors (you did both); a separate "
       "evaluation suite with real models for quality; contract tests for each provider before release.")
    qa("2", "Two models score 17/20 and 19/20. Is the second better?",
       "The sample is too small to be sure; two questions can flip between runs. Use more cases, paired "
       "comparison, repeats and confidence intervals.")
    qa("2", "You marked answers with regular expressions. Risks?",
       "Correct paraphrases fail and answers with extra invented claims pass. Add human review samples or "
       "a model judge validated against human labels.")
    qa("3", "Can an LLM judge be trusted?",
       "Only after measuring agreement with humans. Use a clear rubric, blind and randomise order, watch "
       "for length and position bias, and re-validate when the judge model changes.")
    qa("2", "How do you build an evaluation set?",
       "Real user questions with consent, edge cases, unanswerable ones, adversarial ones and past "
       "incidents. Keep a held-out part you do not tune on.")

    # 15
    ch(15, "injection, data protection, fairness and licences.")
    qa("1", "Where do API keys live?",
       "Environment variables locally, a secrets manager in production; never in code, logs, front ends "
       "or Git. Rotate if exposed.")
    qa("2", "Direct versus indirect prompt injection?",
       "Direct: the user tries to override rules. Indirect: instructions hide in documents, web pages or "
       "tool results. The second is harder because the victim is the user.")
    qa("2", "Your chat web page lets users type any model name. Concern?",
       "With a server-side key, someone could select an expensive model. Use an allow-list, "
       "authentication and per-user quotas.")
    qa("2", "Risks when loading files and models from others?",
       "Malicious or huge files (decompression bombs, hostile PDFs), and unsafe model formats that can "
       "execute code. Limit size and type, use safe loaders, isolate processing.")
    qa("2", "Your recommender uses MovieLens. Can a company ship it?",
       "The dataset licence in your README allows research use with acknowledgement; commercial use "
       "needs permission. Always check data and model licences.")
    qa("3", "How would you check a recommender or classifier for unfairness?",
       "Define who could be harmed, compare quality across groups, check exposure of items and creators, "
       "involve domain owners, and monitor after launch.")

    # 16
    ch(16, "debugging stories: what you check, in order.")
    add(table([["Symptom", "First checks", "Likely fix"],
               ["Answers suddenly worse", "model, prompt, index or library version changed?", "pin, roll back, rerun evals"],
               ["RAG says 'unknown' for known facts", "was evidence retrieved? embedder and prefixes match?", "fix ingestion or search"],
               ["Wrong numbers in summaries", "context cut off? number check output?", "split, verify numbers"],
               ["p95 latency doubled", "longer prompts, cold starts, rate-limit retries?", "trim, warm, back off"],
               ["Bill tripled", "history growth, retry storm, abuse, model change?", "limits, budgets, caching"],
               ["Works locally, fails in cloud", "architecture, memory, read-only disk, env vars", "match the runtime"],
               ["502 from endpoint", "handler exception or timeout in logs", "handle error, adjust timeout"],
               ["Recommender shows same items", "popularity bias, stale training, filters", "diversity, retrain, explore"],
               ["Classifier fails on phone photos", "preprocessing, orientation, size limits", "resize and test real inputs"],
               ["Users see others' data", "shared cache or session state", "stop, isolate by user, notify"]], [.3, .42, .28]))
    qa("3", "Tell me how you handle a live incident.",
       "Confirm impact, mitigate first (rollback, flag off, limit), communicate, find cause from logs and "
       "traces, fix, add a test, write a blameless review. Use your photo-upload bug and thin-image crash "
       "from the Lambda review as honest examples of finding edge cases.")

    # 17
    ch(17, "end-to-end design practice with a repeatable framework.")
    add(flow(("Clarify", "users, scale, risk"), ("Measure", "success metric"), ("Baseline", "simplest design"),
             ("Scale", "data, serving"), ("Protect", "safety, cost, ops")))
    add(table([["Case", "Core design", "Key trade-off", "Metric"],
               ["Internal policy assistant", "RAG with permissions, citations, handoff", "freshness vs cost", "answer accuracy, deflection"],
               ["Support chatbot in a CRM (e.g. Salesforce)", "chat + retrieval + ticket tools with approval", "automation vs risk", "resolution rate, escalations"],
               ["Product recommendations", "candidates + ranker + rules", "relevance vs diversity", "A/B conversion"],
               ["Cheque or form digit reading", "detector + classifier + human review of low confidence", "automation vs error cost", "error rate at coverage"],
               ["Meeting minutes to tasks", "transcript, extraction schema, verification", "completeness vs precision", "task precision and recall"],
               ["Invoice processing", "OCR, extraction, validation rules, queue", "speed vs review effort", "straight-through rate"]],
              [.27, .35, .2, .18]))
    qa("3", "Estimate tokens and cost for 20,000 questions a day with RAG.",
       "State assumptions: about 4 chunks of 500 characters is roughly 500 tokens, plus instructions and "
       "question about 150, answer about 150. Input about 650 x 20,000 = 13 million tokens a day; output "
       "3 million. Multiply by current prices; add embeddings, re-ranking, retries and growth margin.")
    qa("3", "Integrate your model into Salesforce safely.",
       "Component calls server-side Apex, which calls an authenticated endpoint through a named "
       "credential; respect governor limits and long-running callout limits; do not send data you are "
       "not allowed to. Your demo used a public URL and was only validated by a check-only deploy.")
    qa("3", "The business wants 100% accuracy. Respond.",
       "Not achievable for probabilistic systems. Agree an acceptable error rate and cost per error, "
       "route uncertain cases to people, verify what code can, and show measured results.")

    # 18
    ch(18, "short exercises with tested solutions.")
    qa("1", "Return the k most cosine-similar rows.", "Normalise, dot, partition, sort the winners.")
    add(snippet("# --- 1", "# --- 2"))
    qa("1", "Fuse two rankings.", "Reciprocal rank fusion; no score calibration needed.")
    add(snippet("# --- 2", "# --- 3"))
    qa("2", "Implement softmax and top-p sampling.", "Watch overflow and always keep at least one token.")
    add(snippet("# --- 3", "# --- 4"))
    qa("3", "Implement causal scaled dot-product attention.", "Mask before the softmax.")
    add(snippet("# --- 4", "# --- 5"))
    qa("1", "Trim chat history to a budget.", "Walk backwards, keep whole turns, restore order.")
    add(snippet("# --- 5", "# --- 6"))
    qa("2", "Retry with backoff.", "Only retryable errors; jitter; cap attempts; inject sleep for tests.")
    add(snippet("# --- 6", "# --- 7"))
    qa("2", "Write an LRU cache.", "An ordered dictionary gives constant-time operations.")
    add(snippet("# --- 7", "# --- 8"))
    qa("3", "Run async jobs with a concurrency limit.", "A semaphore, and gather keeps order.")
    add(snippet("# --- 8", "# --- 9"))
    qa("3", "Write a minimal safe agent loop.", "Step limit, tool allow-list, errors returned to the model.",
       "Missing for production: argument validation, timeouts, cost limit, approval for writes, tracing.")
    add(snippet("# --- 9", "# --- 10"))
    qa("2", "Compute precision, recall and NDCG at n.", "Discount by log2 of position + 1.")
    add(snippet("# --- 10", "# --- tests"))
    add(P("All ten solutions are in " + M("coding_answers.py") + " with tests that passed when this "
          "playbook was built."))

    # 19
    ch(19, "weaknesses an interviewer may find, and the fix you propose.")
    add(P("Volunteer one of these before you are asked. It shows judgement."),
        table([["Project", "Weakness in the code", "Improvement"],
               ["1", "dense item-item matrix built in memory", "sparse top-k neighbours or approximate search"],
               ["1", "models train when the app starts", "train offline, save, version and load"],
               ["1", "download has no checksum; a broken zip would be reused", "verify, write atomically"],
               ["1", "fixed hybrid weights; min-max sensitive to outliers", "learn a ranker; rank-based blend"],
               ["2", "confidence threshold is not calibration; no unknown-input class", "temperature scaling, OOD check"],
               ["3", "partial text shown before a refusal", "clear or withhold output"],
               ["3", "token estimate ignores system prompt and question", "count with a tokenizer, budget the whole request"],
               ["3", "regex redaction is narrow", "dedicated PII detection"],
               ["4", "'unknown' detected by the text \"don't know\"", "structured flag from the model"],
               ["4", "score gate defaults to 0; whole index rebuilt", "tune threshold; incremental indexing"],
               ["4", "BM25 scores every chunk in Python", "inverted index or search engine"],
               ["5", "map-reduce can stop shrinking and still exceed the window", "enforce a hard limit and fail loudly"],
               ["5", "quote existence is not support", "entailment check or human review"],
               ["all", "no authentication, tracing or deployment pipeline", "add before real users"]], [.1, .46, .44]),
        box("think", "For each row, practise: how would you <b>reproduce</b> it, <b>measure</b> it and "
            "<b>prove</b> your fix?"))

    # 20
    ch(20, "stories told with situation, action, result and lesson.")
    qa("1", "Tell me about a bug you found late.",
       "Lambda review: large phone photos were rejected and a very thin image crashed the handler. You "
       "resized in the browser, handled the empty case, added a test and redeployed. Lesson: test with "
       "real and hostile inputs.")
    qa("1", "A time your result was worse than expected.",
       "The movie hybrid did not beat SVD meaningfully. You reported a tie instead of picking the "
       "best-looking digit.")
    qa("2", "How do you use AI coding assistants responsibly?",
       "Give clear requirements, read every change, run tests, verify claims against real outputs, "
       "protect secrets, and stay accountable for the code.")
    qa("2", "A manager wants to ship without evaluation. What do you do?",
       "Name the concrete risk, offer a small fast evaluation and a limited rollout with monitoring and "
       "rollback, and record the decision.")
    qa("1", "How do you keep learning?",
       "Build small, measure, read primary documentation and papers, and write down what failed.")
    add(h2("Questions to ask them"),
        *bullets("How do you know your AI features are working today?",
                 "What happens when the model is wrong, and who sees it?",
                 "Which parts are workflows and which are truly agents?",
                 "How are cost, safety and releases owned in the team?"))

    # 21
    ch(21, "numbers to know and a plan for the next two weeks.")
    add(table([["Number", "Value to remember"],
               ["Recommender", "100,836 ratings; hybrid NDCG@10 0.114, precision@10 0.091"],
               ["Digits", "linear 92.58%, MLP 97.78%, CNN 99.18%, augmented 99.20%; 121,930 weights"],
               ["Chatbot", "17/20 at 0.36 s vs 19/20 at 0.78 s median (one laptop)"],
               ["RAG", "3B: 24/24 look-ups and 6/8 reasoning with retrieval"],
               ["Summaries", "key facts of 20 (3B): whole 11, cut-off 6, map-reduce 9, refine 15"],
               ["Lambda", "zip 250 MB unzipped; image 10 GB; 15 minute max timeout; 6 MB standard payload"],
               ["Rule of thumb", "English: about 4 characters per token"]], [.22, .78]),
        table([["Days", "Practise"],
               ["1-2", "project pitches aloud; rerun each project and its tests"],
               ["3-4", "Python and libraries; chapter 18 from a blank file"],
               ["5-6", "ML and deep learning; derive softmax cross-entropy gradient"],
               ["7-8", "LLM internals; draw attention and the generation loop"],
               ["9-10", "RAG and chatbot design; add one improvement from chapter 19"],
               ["11", "agents: extend the safe loop with one real tool"],
               ["12", "deployment: redeploy, break it, read the logs"],
               ["13", "two system designs with a friend, 45 minutes each"],
               ["14", "mock interview, rest"]], [.14, .86]),
        box("remember", "The strongest sentence in an AI interview is often: <b>\"I measured it, here is "
            "the number, and here is what that number does not tell us.\"</b>"))
    return s


def cover(c, doc):
    c.saveState()
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(HexColor("#14305A"))
    c.circle(W - 40, H - 40, 190, fill=1, stroke=0)
    c.circle(30, 40, 130, fill=1, stroke=0)
    c.setFillColor(ORANGE)
    c.setFont("Sans-B", 10)
    c.drawString(M_, H - 120, "PROJECTS  →  DEPTH  →  PRODUCTION  →  OFFER-READY")
    c.setFont("Sans-B", 40)
    c.setFillColor(white)
    c.drawString(M_, H - 205, "AI Developer")
    c.drawString(M_, H - 253, "Interview")
    c.setFillColor(YELLOW)
    c.drawString(M_, H - 301, "Playbook")
    c.setFillColor(ORANGE)
    c.rect(M_, H - 320, 90, 4, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Sans", 13)
    for k, line in enumerate(["Real interview questions and model answers, built on five projects:",
                              "recommender, digit classifier, chatbot, RAG assistant, summarizer."]):
        c.drawString(M_, H - 356 - 20 * k, line)
    x, y = M_, H - 430
    for chip in ["Python", "NumPy", "scikit-learn", "TensorFlow", "NLP", "LLM internals", "LangChain",
                 "RAG", "Agents", "MCP", "AWS Lambda", "Docker", "System design", "Security"]:
        w = c.stringWidth(chip, "Sans-B", 9) + 20
        if x + w > W - M_:
            x, y = M_, y - 28
        c.setStrokeColor(HexColor("#94A3B8"))
        c.roundRect(x, y, w, 20, 10, fill=0, stroke=1)
        c.setFont("Sans-B", 9)
        c.drawString(x + 10, y + 6.5, chip)
        x += w + 8
    c.setFont("Sans-B", 54)
    c.setFillColor(YELLOW)
    c.drawString(M_, 190, str(TOTAL_Q))
    c.setFont("Sans", 12)
    c.setFillColor(white)
    c.drawString(M_, 168, "questions with answers, plus tested coding solutions")
    c.setFont("Sans", 11)
    c.drawString(M_, 90, f"{AUTHOR}  ·  December 2026 edition")
    c.setFont("Sans", 8)
    c.drawString(M_, 72, "Study guide. Likely questions, not any company's actual question list.")
    c.restoreState()


M_ = 54
TOTAL_Q = 0

if __name__ == "__main__":
    pages = {}
    for _ in range(2):                       # second pass fills contents and the cover count
        total = build(OUT, story(pages), cover, TITLE, AUTHOR)
        TOTAL_Q = count[0]
    print(OUT.name, total, "pages,", count[0], "questions")
