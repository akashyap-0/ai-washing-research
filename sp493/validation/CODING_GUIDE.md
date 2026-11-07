# Coding guide: is this earnings-call sentence about AI?

Hand coding for the AI-washing project. Two people code the same sentences independently. Please
don't discuss sentences until you've both finished. Expect about 30 seconds per sentence.

## What you see

Each row of `sample.csv` has:

- the company ticker;
- the sentence to code (`text`);
- the sentence just before it (`previous_unit`) and just after it (`next_unit`).

Code only `text`. Use the neighbouring sentences only to work out what "it", "this" or "the
model" refers to.

You are not told why a sentence was chosen, and you are not told its date. Most sentences were
picked at random, so many will have nothing to do with AI. That's expected.

## What you fill in

| Column | Values | Rule |
|---|---|---|
| `coderN_about_ai` | `1`, `0`, `unclear` | `1` if the sentence talks about artificial intelligence (see below); otherwise `0`. Use `unclear` only if the sentence plus its context truly cannot be decided. |
| `coderN_tone` | `positive`, `neutral`, `negative` | **Only when about_ai = 1**; otherwise leave blank. The speaker's stance toward AI in this sentence. **Optional:** skip if short on time. |
| `coderN_notes` | free text | Anything ambiguous, briefly. |

## What counts as "about AI" (1)

The sentence refers to artificial intelligence technology, or to the firm's products, spending,
plans, risks or results that involve it. This includes:

- **Named technology:** AI, artificial intelligence, machine learning, deep learning, neural
  networks, generative AI, large language models, chatbots, AI agents ("agentic"), computer
  vision, natural language processing, predictive models that learn from data.
- **AI products and partners by name:** ChatGPT, Copilot, Gemini, Watson, Einstein, AI features
  in the firm's own products.
- **Infrastructure explicitly for AI:** "data centers to support AI demand", "GPUs for training".
- **Older wording that clearly means AI:** "machine-learning-based fraud detection",
  "predictive analytics that learns from claims data".
- **Questions from analysts about any of the above.**

## What does not count (0)

- **"Model" meaning something else:** business model, operating model, financial model, pricing
  model, a car or product model.
- **Automation, robotics, software or analytics with no sign of AI:** "we automated our billing",
  "our analytics team", "digital transformation".
- **Data centers, compute or chips with no link to AI in the sentence or its context.**
- **"Agent" meaning a person:** insurance agents, real-estate agents, transfer agents.
- **"Inference" or "tokens" in their everyday sense:** "the inference we draw", "loyalty tokens".
- **Safe-harbor boilerplate**, even if it mentions technology risks in general terms.

## Rules for hard cases

1. **Judge the sentence, not the company.** A bank talking about AI counts; a chip maker talking
   about pricing doesn't.
2. **Context resolves references, nothing more.** If `text` says "it's growing fast" and the
   previous sentence is about the firm's AI assistant, code `1`. Never code `1` just because a
   neighbour mentions AI.
3. **A passing mention still counts.** "We're seeing demand across cloud, AI and 5G" is `1`.
4. **The word alone isn't enough.** Code meaning, not keywords: "The model year 2025 lineup" is
   `0`, even though it contains "model".
5. **Don't use outside knowledge.** Don't use what you know about the company or what it did
   later.
6. **Use `unclear` sparingly**, and say why in notes.

## Tone (optional; only for about_ai = 1)

| Tone | Meaning | Example |
|---|---|---|
| `positive` | Opportunity, benefit, growth, excitement | "AI is driving meaningful efficiency gains in our claims process." |
| `negative` | Risk, cost, concern, limitation, disappointment, pulling back | "We're being careful about AI spending until returns are clearer." |
| `neutral` | Factual description, or a question with no stance | "We launched an AI assistant for agents in the third quarter." |

## Worked examples

All examples are made up for illustration.

| # | Sentence | Code | Why |
|---|---|---|---|
| 1 | "Generative AI is now embedded in our customer-service platform." | 1 / positive | Named technology, presented as a benefit |
| 2 | "We continue to refine our operating model across regions." | 0 | "Model" means how the business is run |
| 3 | "Can you talk about how you're using machine learning in underwriting?" | 1 / neutral | Analyst question about AI |
| 4 | "Our agents wrote a record number of policies this quarter." | 0 | Insurance agents are people |
| 5 | "Demand for data center capacity remains strong." (previous sentence about AI training workloads) | 1 / positive | Context ties the capacity to AI |
| 6 | "Demand for data center capacity remains strong." (no AI in context) | 0 | No link to AI |
| 7 | "We automated invoice matching, saving 2,000 hours." | 0 | Automation without any sign of AI |
| 8 | "The new copilot drafts responses for our service reps." | 1 / neutral | AI product described |
| 9 | "Higher costs for AI tools weighed on margins this quarter." | 1 / negative | AI as a cost |
| 10 | "That model has served us well for twenty years." (previous sentence about pricing) | 0 | Pricing model |

## When you're done

Save the file as `sample_labels_<your initials>.csv` and send it back. Don't edit any other column.
Disagreements between coders are settled afterwards in an `adjudicated_about_ai` column.
