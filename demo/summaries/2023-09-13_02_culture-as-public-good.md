---
key: 2023-09-13_02_culture-as-public-good
title: "GenAI & the Creativity Cycle: Can AI help everyone enjoy culture as a global public good?"
speakers: ["Brigitte Vézina (Moderator, Creative Commons)", "Yacine Jernite (Hugging Face)", "Stacey Lantagne (Western New England University)", "Nicholas Garcia (Public Knowledge)"]
date: 2023-09-13
material: sources/talks/2023-09-13_02_culture-as-public-good.md
material_source: publisher transcript (machine-generated)
source: https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-can-ai-help-everyone-enjoy-culture-as-a-global-public-good-LAWN38h6
attribution: "Engelberg Center Live!, *GenAI & the Creativity Cycle: Can AI help everyone enjoy culture as a global public good?* (Sept. 26, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-can-ai-help-everyone-enjoy-culture-as-a-global-public-good-LAWN38h6"
licence: CC BY 4.0 International (https://creativecommons.org/licenses/by/4.0/)
coverage: full (whole ~46-minute recording; several passages garbled by machine transcription, see Material gaps)
summarised_at: 2026-12-17
summarised_by: claude-opus-5-5
---

# GenAI & the Creativity Cycle: Can AI help everyone enjoy culture as a global public good?

**Speaker(s):** Brigitte Vézina (moderator; Director of Policy and Open Culture, Creative Commons), Yacine Jernite (Machine Learning and Society lead, Hugging Face), Stacey Lantagne (law professor, Western New England University School of Law), Nicholas Garcia (Policy Counsel, Public Knowledge) · **Date:** 2023-09-13 (episode published Sept. 26, 2023)

> **Source and licence:** Engelberg Center Live!, *GenAI & the Creativity Cycle: Can AI help everyone enjoy culture as a global public good?* (Sept. 26, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-can-ai-help-everyone-enjoy-culture-as-a-global-public-good-LAWN38h6. Licensed under CC BY 4.0 International (https://creativecommons.org/licenses/by/4.0/).
> **Changes:** this is a summary of that transcript, written by claude-opus-5-5 on 2026-12-17. It paraphrases and shortens; short quotes are verbatim. It is not endorsed by the speakers or the publisher.

> **Provenance legend:** plain text = what the speaker said/showed (from transcript or slides).
> **[Demo]** = something shown working live. **[Claim]** = a speaker assertion that was not demonstrated.
> **[Interpretation]** = the summariser's own reading. Anything not in the material is not included.

## TL;DR (3–5 sentences)

A Creative Commons panel at the Engelberg Center (NYU Law) asked whether generative AI can lower barriers to enjoying culture as a "global public good", a status UNESCO gave culture in a 2022 declaration adopted in Mexico City. Yacine Jernite (Hugging Face) argued that AI's shape is a set of development choices, not an inevitability, citing BigScience's consent- and language-community-based data curation, and pushed for training-data transparency and smaller, task-specific models. Stacey Lantagne, drawing on fan-fiction communities (Archive of Our Own), warned that, like search engines, Facebook and streaming, AI could end up appropriating culture and making it less accessible, and that scraping niche communities strips context and destroys trust. Nicholas Garcia (Public Knowledge) said AI first needs to be accessible, affordable and trusted (digital divide, net neutrality, zero-rating), and pointed to public-interest regulation and public AI infrastructure such as the proposed US National AI Research Resource. Brigitte Vézina closed the governance discussion by arguing copyright is a "blunt tool" and only one of several needed lenses, alongside a social safety net for artists, ethics and community norms.

## Context and problem the talk addresses

- This was the second panel of the "Generative AI and the Creativity Cycle" symposium, hosted by Creative Commons at the Engelberg Center on Innovation Law and Policy at NYU Law. The announcer described the symposium as part of CC's broader consultation with cultural heritage, creative and tech communities on sharing knowledge and culture "in a public interest" in the age of generative AI.
- Vézina framed the panel around a UNESCO declaration adopted in September of the previous year (2022) in Mexico City (transcribed as "Manya cough declaration"). She said it elevated culture, for the first time, to a **global public good** and paved the way for culture to become a **Sustainable Development Goal** in its own right. Currently culture is not a specific goal but is "transversal" across the goals, and there is a large movement to make it a standalone SDG.
- Her definition: a public good benefits all members of society as a whole, but needs public support to be sustainable.
- The tension she set up: AI could lower barriers to enjoying culture, but (as earlier panels that morning had already said) it could also perpetuate cultural power imbalances. The panel's question: how to get this right concretely.

## Main concepts and arguments

### Yacine Jernite (Hugging Face): AI is a set of choices, not an inevitability
- Hugging Face is "mostly a platform": it hosts AI systems that people share, plays a role in moderating them, and offers tools to help people document systems and trace where they come from (provenance, who is represented in the data).
- Hugging Face has co-organised large collaborative efforts to build systems in a way that "hinges on consent". Main example: the **BigScience** project, in which over 1,000 researchers worked together to train one large language model after GPT-3's release. The aim was to address issues of consent, data curation, governance and interaction with current and upcoming regulation.
- Choices made in BigScience (details below): multilinguality, a fixed set of languages, and a requirement that speakers of each language take part in curating its data.
- A second project (garbled; likely a code-model effort comparable to Codex or Copilot) trained only on permissively licensed code and gave people a level of control (opt-out). He stressed this was **not necessarily a copyright issue**, since people had published that code under licences allowing use, but that "there's a place to address consent beyond what regulation is currently providing".
- Core thesis: "it's not a given", there are "tons of development choices" behind any AI system. He described part of his work as "fighting those narratives of inevitability": AI is what it is today only because of how people have chosen to build it so far.
- **Transparency and data governance.** He is "very bullish" on more transparency and disclosure requirements. Trying to regulate what AI systems do without access to the training data is "like shooting ourselves in the foot". The impressive behaviour of a GPT or "the cloud" (likely Claude) is a reflection of human labour, and that should be more in the public eye.
- **Against "one model to do everything".** He called this one of the most damaging trends in AI, along with using generative AI for tasks that need reliability just because it is impressive. Much value could come from making it easy for someone with a dataset and known inputs and outputs to build their own (smaller) AI system, keeping control of their data. (Passage partly garbled.)
- **Data reuse and responsibility.** Generalisation breaks the link between data and intent: someone builds a dataset for one purpose, another person uses it for something else, and it becomes unclear who is responsible when the original creator's wishes are violated.
- **Licensing still to be invented.** There is much still to figure out about licensing that allows openness but has "purpose" (transcribed "proposed") encoded in it; Creative Commons is one of the organisations that started from analysing that question.

### Stacey Lantagne (Western New England University): we have been here before
- She introduced herself as a former English major with no tech background, an IP lawyer who works on behalf of fan creators. Vézina's introduction said she is on the legal committee of the **Organization for Transformative Works (OTW)**, the non-profit behind **Archive of Our Own (AO3)**, which hosts almost 12 million works of fan fiction for over 6 million registered users.
- She feels "very old digitally". When she was in law school, search engines promised access to all human information, but 20 years later "we just put more stuff behind more locked doors". Facebook promised to connect everyone, and "it was a very, very short road from there to the collapse of democracy". She wants to be hopeful about AI but is "really nervous" it will go down the same path.
- **Created scarcity (Sound of Music example).** Her sister could not find any legal streaming copy of *The Sound of Music* to show her children. As children they could just rent it at Blockbuster. Digital distribution should have made access easier, yet "we have literally created all of the scarcity". Libraries struggle with digital collections that carry legal restrictions physical copies don't have: you can resell a physical book, but digital music is locked down.
- Her concern: AI will be used "to appropriate culture from people and then render it more inaccessible" than it already is.
- **Transparency vs. capitalism.** Transparency is important, but legally "we reward companies not being transparent", e.g. by protecting algorithms as trade secrets. There is a real need for transparency and "a capitalist instinct against transparency", and the two "are kind of at war". Her self-described possibly "ridiculous" aim: decouple access to information from capitalism. Tools are built to maximise profit, not access or human connection; Facebook "is a company making people a lot of money selling all of us".
- If transparency can't be achieved, at least communicate with target communities and get their buy-in by showing them concrete benefits, so it doesn't feel like "another instance where people are going to come in with promise but take from us". Until distrust is addressed, there will be many fights over training datasets.
- She called AI as a tool "basically neutral"; it depends on how we use it.
- **Context collapse from scraping (fan works).** AO3's data was scraped (she credited "Abby", likely Abbey Potter, with saying earlier that day that if your data is online it has been scraped). Fan creators felt "very personally victimized": the work was public, but they felt it belonged to a community that understood its context and supported their creativity. Now it has moved into a context where they feel they have lost all control. She acknowledged they never had control once it was online, but some corners of the internet still feel niche and isolated. Crawling everything into one place removes things from their context and intended audience. That causes distrust, which leads people to lock up their work, which makes datasets worse: "a snowball effect".
- **The "best dataset" tension.** AI is only as good as its training data; there is a tension between wanting the best dataset and "not wanting to steal people's stuff". She suggested much of the answer is outreach.
- **Many tiny cultures.** We talk about "culture" as one behemoth, but people belong to many tiny cultures. Even within fandom, two fans might not overlap at all. Part of the fan reaction against their works being used for a ChatGPT dataset was that a maligned, mocked culture found a place to grow, and AI could "steal it and bring us right back to the bigger culture and flatten this out". She was unsure whether this "flatter version of culture" will happen, but said the word "culture" raises the question of whose culture.

### Nicholas Garcia (Public Knowledge): access, affordability, adoption and supporting systems
- Public Knowledge is a DC-based public-interest organisation that promotes freedom of expression, an open internet and affordable access to creative tools and works. His work covers emerging technology, IP and closing the digital divide.
- He linked the panel to long-running fights for the open internet, universal service, against digital discrimination in broadband deployment, and against the "enclosure of the web" as value centralised in platforms.
- For AI to help develop culture as a global public good, two big things are needed:
  1. **AI must be an accessible technology.** That means: **access** (solving the digital divide, so people can connect at all); **affordability** (many AI products are free now, as Google and social media were, but those later cost us in privacy and surveillance and declined in quality; some AI features also sit inside products that need expensive licences); and **adoption** (people must see real benefits and trust must be built between communities and AI).
  2. **Cultural and legal systems** (data policies, intellectual property) that support AI development towards an open, shared culture, build trust and make data practices inclusive and equitable, so global public culture is represented more fully.
- **Foundations first.** Thinking about problems and solutions inside AI is exciting, but the underlying issues still matter: digital divide, net neutrality. In many places, including outside the US, **zero-rating** and non-net-neutral policies limit people's internet to the social media platforms that zero-rate themselves in data plans. That doesn't build an open future, because everything will pass through these gatekeepers. Eliminating digital discrimination and "redlining" in internet distribution builds more inclusive data environments.
- **Bias.** He wanted to "lift up" women and people of colour in the US who worked on algorithmic accountability "long before this current wave of AI hype", and said we should adopt solutions people have already developed.
- **Excitement is warranted.** Machine translation has made huge leaps thanks to AI; robust, inexpensive, on-demand "Star Trek style universal translator" capability would be a game changer for society and global culture.

### Brigitte Vézina (Creative Commons): copyright is one lens, and a blunt one
- CC licences are foundational scaffolding for open sharing of culture and knowledge on the web. She asked whether generative AI could help not only access, use and remix, but also **sustain** that open infrastructure, which she described as at risk from other models threatening public infrastructure.
- In the governance discussion she said the reflex so far has been to treat copyright as the governance model, almost exclusively. CC is often asked whether it could build that new model (for access to works for training and for the copyright status of AI outputs). But copyright is "a very blunt tool" that doesn't reach the needed nuances. Governance should also include: a **social safety net for artists**, an **ethical framework** beyond copyright rules, and **community norms** worked out through practice and experience. CC wants its community to come together to find solutions that reflect problems on the ground.

## Approaches, methods and patterns

- **Consent-based, community-curated training data** (Jernite, BigScience): only include a language if speakers of that language take part in curating its data.
- **Permissive-licence-only training data plus opt-out** for a code model (Jernite).
- **Documentation and provenance tooling** on a model-sharing platform (Hugging Face).
- **Disclosure requirements / training-data transparency** as a precondition for regulating AI (Jernite, supported by Lantagne).
- **Community outreach and buy-in**, showing concrete benefits, as a fallback when transparency is not achievable (Lantagne).
- **Small, task-specific models** built by data holders who keep control of their data, instead of one general model (Jernite).
- **Public-interest regulatory standards**, modelled on US broadcasting and cable obligations (Garcia).
- **Public-sector participation in AI**, including values built into research funding criteria (Garcia).
- **Multi-pronged governance**: copyright plus safety nets, ethics and community norms (Vézina); "multidisciplinary" practice borrowing from security (Jernite).

## Implementation details and workflows

- **BigScience choices** (Jernite): over 1,000 researchers trained one LLM. The goals included access and transparency. The model was meant to be multilingual, which was unusual at the time, and to let people control how they were represented. The team chose a fixed set of focus languages, and a language was only included in training data if first-language speakers were involved in curating it. Consequence: the model had no exposure to German, a relatively high-resource language. When asked why, the answer was that they had no German speakers available to check the work.
- **Code model** (Jernite; project name garbled as "code that needed for ENCODE projects"): trained only on permissively licensed content, then gave people control (an opt-out), framed as addressing consent beyond what licences and regulation require.

## Examples, demos and case studies

No live demos (audio panel, no slides).

- **BigScience** and the code-model project (Jernite), above.
- **Reconstructing ruins** (Jernite): given scans of ruins, generative AI could show what a site might have looked like, a "fantastic application". But because systems are trained on whatever data is available without examining its biases, the reconstruction will probably reflect current cultural beliefs about how things worked in the past. This moves us away from good science and good history "in a way that's very subtle".
- **The Sound of Music** unavailable on any legal streaming platform (Lantagne).
- **AO3 scraping** and fan creators' reaction (Lantagne).
- **Curationist** (transcribed "curation test project"), mentioned in earlier panels, helps people search art better and more accurately (Lantagne).
- **Tools to work out public-domain or CC-licence status** of works, which others had discussed. Unclear copyright status is a big barrier (Lantagne). Garcia similarly suggested AI to help people understand and pick CC licences.
- **Teenagers and data governance** (Jernite): about a year earlier he ran a 90-minute data-governance session with teenagers, who "had a lot more to say about it than some of my colleagues". Asked "if you put something on the internet, is it free for anyone to use?", answers split by gender: many boys said yes ("now it's your problem"); the girls said no, they had posted it for a purpose, to share with friends. He linked this to how the AI industry's developers tend to treat everything as free to use under "a very, very rough definition of fair use". (Passage partly garbled.)
- **Machine translation** progress (Garcia).
- **US National AI Research Resource** (Garcia), below.
- **Cable competition** (Lantagne): for a long time the government kept phone companies out of cable. When it stepped aside, cable prices moved a lot. She used this to argue for balancing government and private interests.
- **Wikipedia** (Jernite, Lantagne), below.

## Problems, failed approaches and lessons learned

- **Past technology promises that failed** (Lantagne): search engines (more locked doors), Facebook (profit and harm to democracy), digital media (artificial scarcity, DRM, library licensing limits).
- **"Free" platforms that degraded** (Garcia): Google and social media were free but came at growing costs in privacy, surveillance and declining quality; AI could follow.
- **Enclosure of the web** into centralised platforms (Garcia), and the risk that zero-rating makes AI flow through gatekeepers.
- **Scraping niche communities causes a distrust snowball** (Lantagne).
- **Indiscriminate data collection bakes in bias** (Jernite, ruins example). He also said someone had called AI today a "rage machine" (possibly mis-transcribed) because of how it's trained.
- **Machine-learning people reinventing the wheel** (Jernite): people who have worked on security for decades say they already know how to make things safe and secure. ML needs "more humility" and more multidisciplinary practice.
- **Don't let the perfect be the enemy of the good** (Lantagne): she has never seen public-interest governance done perfectly. Act when it's good enough, while accepting the fear of making the wrong move and adjusting as you go.

## Evaluation, benchmarks and quantitative results

No evaluations or benchmarks. Numbers mentioned:
- BigScience: over 1,000 researchers trained one LLM (Jernite).
- AO3: over 6 million registered users, almost 12 million works of fan fiction (Vézina's introduction).
- Teen data-governance session: about an hour and a half, about a year before the panel (Jernite).
- SDGs: Vézina said culture is not one of the goals ("seven key one" in the transcript; presumably the 17 SDGs).

## Trade-offs, limitations and open challenges

- **Best dataset vs. not taking people's work** (Lantagne).
- **Transparency vs. trade-secret and profit incentives** (Lantagne).
- **Language coverage vs. community involvement**: BigScience gave up German rather than include it without speaker oversight (Jernite).
- **Openness vs. purpose limits** in licensing, still unsolved (Jernite).
- **Government stewardship vs. private-sector dynamism**, a hard balance humans are bad at keeping (Lantagne).
- **Responsibility when datasets are reused** for purposes the creators didn't intend (Jernite).
- **Copyright as governance** is too blunt (Vézina).
- **Flattening of culture**: aggregating many small cultures into one model could erase them (Lantagne, uncertain whether it will happen).

## Points of disagreement

Mostly agreement, with differences in emphasis:
- **Priorities.** Garcia stressed fundamentals outside AI (digital divide, net neutrality). Jernite agreed it is important not to divert resources from those, but said progress must be made on all fronts together, including where AI exacerbates existing power positions, through transparency.
- **Can transparency work?** Jernite was "very bullish" on disclosure requirements. Lantagne agreed in principle but doubted it is achievable under current incentives, and proposed community buy-in as a fallback.
- **Role of government vs. private actors.** Garcia argued AI need not be "purely the domain of private actors" and that the public sector could build AI and embed values through funding. Lantagne wanted government involved as steward of public goods, but stressed balancing it with private interests, citing cable competition, even though she had been "fighting against capitalism" earlier.
- **Tone.** Lantagne was the most cautious (she called herself "a lot of negative"). Garcia explicitly urged staying "excited". Lantagne also called AI "basically neutral", while Jernite emphasised that design choices shape it.

## Emerging or unconventional ideas

- **AI as a spur to revive the commons** (Garcia): as people see value in aggregated shared cultural data, this is a chance to rekindle excitement about openness, sharing, digital public infrastructure and building things collectively.
- **AI as a counterculture that exposes how culture is made** (Garcia): AI is "laying bare" that all culture builds on other culture, a core idea of the openness movement and of fandom. That is a chance to stop pretending works spring fully formed from individuals' heads or movie studios.
- **Make space rather than predict** (Jernite): we don't need to predict where counterculture will come from, only leave room for people to build projects. He doubted Wikipedia could be started today, because a few players now control the whole AI development chain and decide what gets in at each stage.
- **Wikipedia as a hopeful precedent** (Lantagne): she had written it down as the one thing that turned out better than expected. Once people were warned off it; now it's "the only place on the internet I trust".
- **Openness licences with purpose encoded** (Jernite).
- **AI to help people choose CC licences or determine copyright status** (Garcia, Lantagne).
- **Embedding values in public research-funding criteria** (Garcia, NAIRR).
- [Interpretation] Lantagne's "many tiny cultures" point and Jernite's language-community curation share an idea: representation decided by and with specific communities, not by aggregate scraping.

## Tools, frameworks, models and technologies mentioned

| Name | What it is / how it was used in the talk |
|---|---|
| Hugging Face | Jernite's employer; platform for sharing AI systems, with moderation and documentation/provenance tools |
| BigScience (model unnamed) | Collaborative LLM project, 1,000+ researchers, consent-oriented multilingual data curation |
| Code-model project (name garbled) | Trained only on permissively licensed code, with an opt-out; compared to Codex / Copilot |
| GPT-3 | Its release prompted BigScience |
| GPT, "the cloud" (likely Claude) | Examples of impressive systems whose behaviour reflects human labour |
| ChatGPT | Fans objected to their works being used in its dataset (Lantagne) |
| Machine translation | Example of real AI progress (Garcia) |
| Creative Commons licences | Open-sharing infrastructure; AI could help people pick licences |
| Curationist | Art-search project mentioned in earlier panels (Lantagne) |
| Archive of Our Own (AO3) | Fan-fiction archive run by OTW; its data was scraped |
| Wikipedia | Example of a commons project that succeeded |

## Referenced resources (papers, repos, sites, laws, organisations, people)

No slides; nothing was read off screen, and no URLs were given.
- UNESCO declaration adopted in Mexico City, September 2022 (transcribed "Manya cough declaration"), naming culture a global public good.
- UN Sustainable Development Goals.
- Organization for Transformative Works (OTW) and Archive of Our Own (AO3).
- Public Knowledge; Creative Commons; Hugging Face; Engelberg Center on Innovation Law and Policy, NYU Law.
- US National AI Research Resource (NAIRR, proposed): would extend public pools of computing and other resources to public institutions for research, with a preference for projects addressing civil rights, bias and discrimination, accountability and oversight (Garcia).
- US public-interest requirements for broadcasters and cable operators (Garcia).
- Net neutrality, zero-rating, digital redlining (Garcia).
- Trade-secret protection of algorithms (Lantagne).
- Earlier-panel speakers referenced: "Amanda" (likely Amanda Figueroa, Curationist), on taking works out of their intended audience; "Abby" (likely Abbey Potter, Library of Congress), on scraped data.
- *The Sound of Music*; Blockbuster; Facebook; Google.
- Star Trek universal translator (as an analogy).
- Kirk/Spock fan fiction and 1970s zines (audience member).

## Audience Q&A

**Q1 (unnamed audience member, ~00:33:02):** Beyond how AI can help us enjoy culture, how should we govern AI to get the culture we want? What lessons from data governance, commons governance and other digital public infrastructure apply now, e.g. the "strange new conversation" about red teaming as public oversight, and from years of thinking about licensing and well-governed public-interest projects?
- **Garcia:** Look at telecom: long-standing public-interest requirements for broadcasters and cable operators in the US; consider similar regulatory structures for AI companies. It's "not a done deal" that AI belongs purely to private actors; the public sector can develop AI and take part in the ecosystem. Example: the proposed National AI Research Resource, which builds a preference for civil-rights, bias and accountability research into funding.
- **Lantagne:** She has never seen it done perfectly, because it's hard. Don't let the perfect be the enemy of the good. Government should be involved as steward of public goods, balanced with private interests (cable-competition example). Humans are bad at keeping balance, so keep adjusting.
- **Jernite:** ML people need more humility. Security experts have studied safety for decades; don't reinvent the wheel; practise multidisciplinary work.
- **Vézina:** Copyright has been the reflex governance model, but it is blunt. Add a social safety net for artists, ethics beyond copyright rules, and community norms.

**Q2 (unnamed audience member who described themselves as a British non-binary fandom person, ~00:40:00):** Fandom spaces like AO3 are among the purest internet countercultures, and their copyright architecture is central to them. Fan fiction predates the internet (photocopied, stapled zines of Kirk/Spock fic swapped at 1970s conventions), but the internet made it a radical culture that outsiders barely noticed. What genuinely countercultural opportunities might generative AI create that we aren't seeing?
- **Lantagne:** Fandom has always been pushed forward by groups facing resistance. AO3 and OTW succeeded (though it is "always an uphill battle") because space was carefully cultivated for a counterculture that kept being thrown off other places. Given space to grow, such cultures happen better. Then her "many tiny cultures" point and the fear of AI flattening them.
- **Jernite:** No need to predict; make space for people's projects. Wikipedia probably couldn't start today, given concentrated control of the AI development chain.
- **Lantagne:** She had written down Wikipedia as her own example of hope.
- **Garcia:** AI could promote openness and the collective benefit of sharing. A fandom-like counterculture opportunity: AI lays bare that all culture is built on other culture, so stop pretending works spring fully formed from individuals or studios.

## Notable quotes (short, verbatim, ≤ 15 words each, max 3)

- "we have literally created all of the scarcity" (Stacey Lantagne)
- "fighting those narratives of inevitability" (Yacine Jernite)
- "copyright is only one lens to look at these issues. And it's a very blunt tool" (Brigitte Vézina)

## Material gaps and uncertainties

- **Machine transcript, no slides.** Several passages are garbled; summarised meanings there are best-effort:
  - Jernite's opening (00:05:02): the code-model project ("the code that needed for ENCODE projects in something like codecs, or different copilot", "content of two or three promises", "a level of talent") is unclear. The reading "permissively licensed content plus opt-out" is inferred from context; the project's name is not recoverable from the material. [Interpretation] It may be BigCode, but the transcript does not confirm this.
  - Jernite at 00:23:38 (small task-specific models, "good for America", "keeping control of our European") is partly unintelligible.
  - Jernite at 00:30:35, second paragraph (on the industry's "rough definition of fair use") is partly garbled; "proposed encoded in it" is read as "purpose encoded in it".
  - "AI ... is a rage machine" (00:20:22) may be a mis-transcription (e.g. "average machine"); unclear.
  - "the cloud" (00:16:13) is probably "Claude", not confirmed.
  - "seven key one" for the number of SDGs is garbled.
  - "I mean, Brennan." (00:34:07) is unexplained.
- **Name corrections (confirmed by corpus.json or in-transcript context):** "during night from Hudson face" / "hugging faith" → Yacine Jernite, Hugging Face; "sec land teams" → Stacey Lantagne; "Rumsey archive of our own" / "a oh three and OT double" → Archive of Our Own (AO3) and OTW (the full organisation name is in the introduction); "big funds workshop" → BigScience (the name appears correctly later in the transcript); "curation test project" → Curationist (corpus.json lists Curationist as an organisation in this corpus); "Abby" → likely Abbey Potter and "Amanda" → likely Amanda Figueroa (both earlier-panel speakers in corpus.json; attribution based on first names only); "with the PDF" / "the PDF" (00:44:47) → Wikipedia, following Jernite's preceding mention of Wikipedia; "public council" → Policy Counsel, Public Knowledge.
- **Not corrected:** "Manya cough declaration" is left as transcribed. [Interpretation] It is very likely the UNESCO MONDIACULT 2022 declaration, but neither corpus.json nor the transcript confirms the spelling.
- **Speaker labels:** Several moderator turns appear as inline "Brigitte Vézina:" labels inside other lines (00:19:38, 00:24:25, 00:45:57). At 00:24:25 one line combines a Vézina question (whether Lantagne was in law school when Creative Commons started) and Lantagne's reply (her education was dated as soon as she graduated). The audience questions at 00:33:02 and 00:40:00 have no speaker label and stay under the preceding speaker's turn; they are clearly audience members. At 00:16:09 Vézina's "That's something you're building, right?" seems addressed to Jernite, who answers. Labels otherwise look consistent with content.
- **Truncated turns:** Garcia (00:23:38 boundary), Jernite (00:32:35 boundary, "I was making") and Jernite (00:44:02, ending "within if") are cut off mid-sentence. The audience member's final line at 00:40:00 ("Yeah, maybe not right now.") may belong to a panellist.
- **Introduction mangled:** Jernite's bio (co-organiser and data area chair for a large-language-model workshop) and Vézina's opening remarks are partly garbled.
