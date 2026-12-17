---
key: 2023-09-13_04_copyright-and-open-data
title: "GenAI & the Creativity Cycle: Copyright and open sharing of heritage collections and data: bounty or bane for creativity in the age of AI?"
speakers: ["Marta Belcher (Moderator, Filecoin Foundation)", "Aviya Skowron (EleutherAI)", "Dave Hansen (Authors Alliance)", "Rebekah Tweed (All Tech Is Human)", "Eryk Salvaggio (Siegel Family Endowment)"]
date: 2023-09-13
material: sources/talks/2023-09-13_04_copyright-and-open-data.md
material_source: publisher transcript (machine-generated)
source: https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-copyright-and-open-sharing-of-heritage-collections-and-data-bounty-or-bane-for-creativity-in-the-age-of-ai-IX7F5DpJ
attribution: "Engelberg Center Live!, *GenAI & the Creativity Cycle: Copyright and open sharing of heritage collections and data: bounty or bane for creativity in the age of AI?* (Sept. 28, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-copyright-and-open-sharing-of-heritage-collections-and-data-bounty-or-bane-for-creativity-in-the-age-of-ai-IX7F5DpJ"
licence: CC BY 4.0 International (https://creativecommons.org/licenses/by/4.0/)
coverage: full (whole ~43-minute panel transcribed; no slides; parts of Aviya Skowron's turns are badly garbled)
summarised_at: 2026-12-17
summarised_by: claude-opus-5-5
---

# GenAI & the Creativity Cycle: Copyright and open sharing of heritage collections and data: bounty or bane for creativity in the age of AI?

**Speaker(s):** Marta Belcher (moderator, Filecoin Foundation), Aviya Skowron (EleutherAI), Dave Hansen (Authors Alliance), Rebekah Tweed (All Tech Is Human), Eryk Salvaggio (Siegel Family Endowment) · **Date:** 2023-09-13 (Creative Commons "Generative AI and the Creativity Cycle" symposium at the Engelberg Center, NYU Law; episode published 28 Sept 2023)

> **Source and licence:** Engelberg Center Live!, *GenAI & the Creativity Cycle: Copyright and open sharing of heritage collections and data: bounty or bane for creativity in the age of AI?* (Sept. 28, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-copyright-and-open-sharing-of-heritage-collections-and-data-bounty-or-bane-for-creativity-in-the-age-of-ai-IX7F5DpJ. Licensed under CC BY 4.0 International (https://creativecommons.org/licenses/by/4.0/).
> **Changes:** this is a summary of that transcript, written by claude-opus-5-5 on 2026-12-17. It paraphrases and shortens; short quotes are verbatim. It is not endorsed by the speakers or the publisher.

> **Provenance legend:** plain text = what the speaker said/showed (from transcript or slides).
> **[Demo]** = something shown working live. **[Claim]** = a speaker assertion that was not demonstrated.
> **[Interpretation]** = the summariser's own reading. Anything not in the material is not included.

## TL;DR (3–5 sentences)

Moderator Marta Belcher framed AI and copyright as three buckets (inputs, outputs, copyrightability) and spent most of the panel on inputs. Dave Hansen argued that long-standing US precedent (facts and ideas are unprotected; fair use allows copying to extract them, as in plagiarism detection, Google Books and search) is probably right, so AI should be judged by its outputs, using the ordinary "substantial similarity" test. Eryk Salvaggio countered that training a generator on, say, his mother's 40 beach paintings creates a product that competes with the data's original purpose, and called for a US conversation about "data rights" and later for "systemic authorship" of AI outputs. Aviya Skowron stressed the technical facts: without documentation there is no way to verify what a model was trained on, true attribution is technically impossible, and measured memorization rates are low; she and Rebekah Tweed favoured non-copyright levers such as the Writers Guild of America's labour approach, Creative Commons preference signalling and new legislation.

## Context and problem the talk addresses

The panel was part of a Creative Commons symposium, held as part of a broader consultation with the cultural heritage, creative and tech communities about sharing knowledge and culture "thoughtfully and in the public interest" in the age of generative AI (announcer). The underlying tension, as the moderator summed it up: creators want transparency about what goes into models and possibly compensation, while important legal precedent lets machines learn from what is publicly available (the basis of things like search). The question is whether copyright law, other law, norms or technology is the right tool to address creators' concerns without damaging the commons and fair use.

## Main concepts and arguments

### Marta Belcher's framing: three buckets
Belcher divided AI-and-copyright issues into:
1. **Inputs**: the copyright implications of material used to train models ("where a lot of the action is right now").
2. **Outputs**: what happens when outputs look a lot like existing works, or are used "for evil instead of good".
3. **Copyrightability**: whether AI-authored works can be registered, and if so whose copyright it is (the coder, the machine, the prompter).

### Inputs: Dave Hansen's precedent argument
- Mass use of copyrighted works to build tools is not new; it goes back to the early 2000s.
- Two features of US copyright law underpin it: (1) copyright never protects **facts or ideas**, preserving a commons of ideas that has been vital for the internet and online communication; (2) technologies that extract facts or ideas from creative works are valuable, and the **fair use** doctrine has allowed copying for that purpose.
- Precedents: a plagiarism-detection lawsuit "over 10 years ago"; the Google Books case and a case transcribed as "hiding trust" (see Material gaps), both often cited for training data. The same principle is "the foundation" of web search and web scraping.
- His view: these precedents are "probably right". New technology should be judged not by the technical process used to pull data apart, but by **what the outputs look like** relative to existing creative inputs.

### Inputs: Eryk Salvaggio's "competing use" argument
- As an artist he has used scraped datasets since "the GAN days"; scraping was tolerated because "it's research".
- What changed: the use is no longer research distinct from the data's original purpose. "Dataset" sounds abstract, but if his mother posts 40 oil paintings of the beach in Maine, "she has built a dataset". A tool that can then make "1000 pictures of the beach in your style" is an output system **in competition with the original intention** of that data.
- He contrasts this with legitimate research use (e.g. studying hate speech on Reddit or Twitter to gain novel insights).
- Law is based on precedent, but an unprecedented technology may be "an opportunity to rethink some of those rules". The data is expression (paintings, poetry), and using it to analyse and reproduce should shift the conversation.

### Inputs: Aviya Skowron's technical points
Skowron (corrected by the moderator to "nonprofit"; EleutherAI per corpus) does primary research on interpretability and memorization, mostly in language models, so she limited her remarks to text, saying images raise different problems.
- **No verification without documentation.** There is currently no way to verify whether a model was trained on a given input unless the dataset is documented. She expects this to become critical but sees it being pushed aside.
- **Incentives run against documentation** in the US: the largest players' incentives are not to document publicly (they may have internal documentation).
- **Attribution is technically impossible** in the traditional sense. There is no way to take an output and trace which inputs contributed to it. She mentioned what she understood to be Copilot's implementation (transcribed "CO pilots"): it searches the training data for the output and reports matches, which she called a decent guess but different from real attribution.
- Her interest in attribution comes partly from her own background in drawing, not only from research.

Belcher added that companies cannot really be blamed for not being transparent: as soon as they name sources X, Y and Z, they face three lawsuits. The open question is how to create incentives for transparency.

### Inputs: Rebekah Tweed on policy windows and norms
Tweed introduced All Tech Is Human (a Manhattan-based nonprofit with a global lens, building the "responsible technology ecosystem" and diversifying the tech pipeline so that those most at risk get "a prominent seat at the table").
- Generative AI's public visibility gives a chance to bring more stakeholders, including policymakers, into the conversation; AI has been "quietly impacting us for years".
- "Technologies do not fall fully formed from the heavens"; humans build them and should have a say.
- Three avenues: (1) **interpreting existing law**: the US Federal Trade Commission is examining how consumer protection law applies and accepting comments; the **US Copyright Office** was accepting comments "through mid October"; (2) **new legislation**: the EU AI Act, "in the final stages" and expected to pass by year end; Senator Schumer's "safe Innovation" initiative (meeting stakeholders that day); and a bipartisan bill introduced "last Friday" by Senators Blumenthal and Hawley, transcribed as the "US AI Act", which she called comprehensive and possibly the one to cross the finish line; (3) **norms**: shaping usage norms now is faster than law, and the symposium is part of that.

### Dave Hansen: what is at stake if creators' reactions drive copyright change
- Copyright is a "blunt instrument" and extremely broad: it attaches instantly to every creative work (everyone in the room had probably created one that morning). Without defences like fair use, a quotation could be a lawsuit worth **$150,000 per work infringed** (statutory damages).
- Making things like lack of attribution into infringement could have **chilling effects** on long-standing research and on creative uses (a workshop the day before showed many artists using the tools).
- Restricting the extraction of facts and patterns from creative works would hit text and data mining broadly. Examples: **medical imaging** (often copyrighted, though people don't think of it that way) used to detect disease and plan treatment; a **Stanford project analysing police body-cam footage** to study how police interact with people.

### Which instrument? Norms, tech, data rights, labour
Belcher asked whether the answer is norms (citing **robots.txt** as a non-legal norm for web scraping), technology, or law, and if law, which law.
- **Salvaggio: data rights.** Generative AI is a chance to ask what data rights mean. Posting online should not mean losing control; if sharing a drawing means it can be "used against me" by a for-profit model, that discourages exactly the free sharing Creative Commons was created to support. Platforms and social media companies claim the right to sell what users share; that is a lever to resist. He called data rights "a really undervalued conversation" in the US.
- **Belcher** linked this to CC licences, which exist so creators can clearly communicate how works may be used, in order to share more rather than take things out of the commons.
- **Skowron: understand the use cases.** People's concerns differ: misuse, compensation, attribution, acknowledgement as contributors. Copyright is not the one solution. EleutherAI (as she put it, "we") supports the **Writers Guild of America** approach, which treats it as a labour issue (people's ability to make a living), correctly identifying where leverage and pressure lie; it "almost doesn't matter what the tech is doing" if an executive decides to replace your job.
- **Tweed** agreed: this is about creative professionals' collective livelihoods if everyone's works are scraped by for-profit companies "to then do your job for you". "Novel problems call for novel solutions." She praised Creative Commons' exploration of **preference signalling**, letting creators say if and under what circumstances their data and creations may be used, as part of a "multi-pronged approach".
- **Hansen: regulate harms at the output side, protect the commons.** Outside copyright, he sees room for regulation on outputs used for **fraud or disinformation**, and probably on exploitation of people's personas (**rights of publicity**). More broadly, we all benefit from "uncompensated and unconsented" use of others' works; that is how we learn from reading books. Technology changes the conversation somewhat, but free exchange of ideas has produced enormous innovation and must be protected.

### Outputs
- **Hansen:** "Copyright 101": a near-identical copy infringes unless there is permission or a defence such as fair use. Courts use **substantial similarity**, which doesn't require a perfect copy. That standard is "a pretty good place to start" for AI outputs. He cited **Matt Sag** (law professor at Emory) on memorization and his **"Snoopy problem"**: ask for a drawing of Snoopy and you get Snoopy, a copyright problem. There are ways to guard against this at the system level, but assessing the individual output is the right starting point.
- **Skowron:** memorization is an active research area (emerging literature). Some things reduce its risk. [Claim] The highest rate anyone has found in a study is "under 5%", and in a real-world setting "way less than 1/10 of 1%". She agreed (citing what "Matthew said", probably Sag) that customer-facing products can add guardrails, e.g. translating a request for Mickey Mouse into something that doesn't immediately invoke Mickey Mouse. Everyone is "on this rapid journey" to solutions.

### Copyrightability
- **Hansen (state of US law):** copyright requires **human authorship**. The Copyright Office set that standard for registration, and one court case so far, transcribed "Thaler versus promoter" in the DC District Court, affirmed that an AI-generated work with no human creativity added is not protectable. Non-binding Copyright Office registration guidance says mixed works must **disclose the AI-generated parts**, which receive no protection; this is hard where human and AI creation are "very melded together".
- **Salvaggio: "systemic authorship".** We give AI too much credit; it is "not like a guy in a box". AI is "a set of entanglements" between people making training data, people building models, people building content-moderation systems that block outputs, prompters, and people recirculating images. Saying "the AI made the picture" cuts out this systemic understanding and comes "dangerously close" to calling the AI creative, which is unhelpful for copyright. A closer analogy is **film**, with its many credited roles (best boy, gaffer, writer, director). Rather than "the AI can't hold copyright so the work can't be copyrighted", treat outputs as a **collective authorship** problem. "Everything is a Remix" doesn't mean discarding authorship, citation or labour, but looking at the collaborative process. He added he is not a lawyer.
- **Belcher** recalled that when the camera arrived, a case went to the Supreme Court over whether a photographer could hold copyright in a work made through a machine (case not named).

### Closing summary (Belcher)
Inputs: a desire for compensation and transparency versus the need to protect precedent enabling the commons, free sharing, speech and fair use. Open question: copyright, other laws, or norms. "This is really just the beginning of the conversation."

## Approaches, methods and patterns

- **Judge AI by outputs, not process** (Hansen): apply substantial similarity to individual outputs; regulate fraud, disinformation and persona exploitation separately.
- **Purpose-based distinction** (Salvaggio): research use that studies data vs. generative use that competes with the data's original intention.
- **Dataset documentation** as a precondition for any verification of training inputs (Skowron).
- **System-level guardrails** in customer-facing products, e.g. rewriting prompts that invoke protected characters (Skowron, Hansen).
- **Labour-based leverage** (WGA model) instead of copyright (Skowron, Tweed).
- **Preference signalling** by creators (Tweed, referencing Creative Commons' exploration); **robots.txt**-style norms (Belcher's question).
- **Policy participation**: submit comments to the FTC and US Copyright Office; engage on pending legislation (Tweed).
- **Systemic / collective authorship** as a frame for copyrightability (Salvaggio).

## Implementation details and workflows

None in the material beyond Skowron's description of Copilot-style "attribution" (searching the training set for an output) and of prompt-level guardrails.

## Examples, demos and case studies

No demos. Examples used:
- Salvaggio's mother's 40 oil paintings of the beach in Maine as a "dataset"; generating "1000 pictures of the beach in your style".
- Research on hate speech on Reddit or Twitter as legitimate data use.
- Plagiarism-detection lawsuit; Google Books; "hiding trust" case; web search and scraping.
- Medical imaging for disease detection; Stanford police body-cam research.
- Writers Guild of America labour approach.
- Matt Sag's "Snoopy problem"; Mickey Mouse prompt rewriting.
- "Thaler versus promoter" (DC District Court); Supreme Court case from when the camera came out, on photographers' copyright (unnamed).
- Salvaggio organised an exhibition of AI pieces at DEF CON (moderator's introduction).

## Problems, failed approaches and lessons learned

- Incentives push AI companies **not** to document training data publicly, because disclosure invites lawsuits (Skowron, Belcher).
- Current "attribution" features only approximate provenance by searching training data (Skowron).
- The Copyright Office's disclosure requirement for AI parts is hard to apply when human and AI contributions are intertwined (Hansen).
- Broad copyright expansion risks chilling research and creative uses (Hansen).
- Sharing online without control discourages sharing (Salvaggio).

## Evaluation, benchmarks and quantitative results

- **Memorization rates** (Skowron, [Claim], no studies named): highest found in any study "under 5%"; in a real-world setting "way less than 1/10 of 1%".
- **Statutory damages** (Hansen): up to $150,000 per work infringed.
- **Timeline facts** (Tweed, as of 13 Sept 2023): Copyright Office comments open through mid-October; EU AI Act expected to pass by end of year.

## Trade-offs, limitations and open challenges

- Creator control and compensation vs. the commons, fair use and machine learning from public data.
- Copyright's bluntness: strong tool, wide collateral damage.
- No technical means to verify training inputs or to attribute outputs.
- Memorization can be reduced, not eliminated; work is ongoing.
- Human-authorship requirement leaves mixed human/AI works in a hard position.
- How to create incentives for transparency without triggering litigation.

## Points of disagreement

- **Inputs:** Hansen holds that copying to extract facts and ideas is legitimate and precedent "probably right"; judge outputs. Salvaggio argues generative use competes with the original data's purpose and that an unprecedented technology justifies rethinking precedent. Belcher explicitly framed these as "both sides".
- **Control vs. free exchange:** Salvaggio says posting online shouldn't mean losing control (data rights); Hansen says society has always benefited from "uncompensated and unconsented" use of others' works, as in learning from books, while conceding technology changes the conversation somewhat.
- **Where to intervene:** Hansen favours output-side regulation (fraud, disinformation, publicity rights). Skowron and Tweed favour labour-based approaches and preference signalling; Tweed also promotes new AI legislation; Salvaggio favours data-rights mechanisms aimed at platforms. All four agreed copyright alone is not the answer.
- **Copyrightability:** Hansen described the human-authorship rule neutrally; Salvaggio called the "AI made it, so no copyright" reasoning unhelpful and proposed systemic authorship.

## Emerging or unconventional ideas

- "Your mom's paintings are a dataset": reframing everyday creative posting as dataset-building (Salvaggio).
- **Systemic authorship**, modelled on film credits, for AI outputs (Salvaggio).
- Treating generative AI's public visibility as a rare policy window to involve more stakeholders (Tweed).
- Medical imaging as copyrighted material, illustrating how broad copyright restrictions would reach unexpected domains (Hansen).
- Prompt translation as a guardrail against reproducing iconic characters (Skowron).

## Tools, frameworks, models and technologies mentioned

| Name | What it is / how it was used in the talk |
|---|---|
| GANs | Earlier generative models; Salvaggio used scraped datasets "back to the GAN days" |
| Copilot (transcribed "CO pilots") | Cited by Skowron as an "attribution" implementation that searches training data for the output |
| Language models | Focus of Skowron's interpretability and memorization research |
| Plagiarism detection software | Example of lawful copying to extract information (Hansen) |
| Web search / web scraping | Built on the same facts-and-ideas principle (Hansen, Belcher) |
| robots.txt | Non-legal norm letting websites opt out of scanning (Belcher) |
| Creative Commons licences / preference signalling | CC licences communicate permitted uses; preference signalling explored by CC for AI use (Belcher, Tweed) |

## Referenced resources (papers, repos, sites, laws, organisations, people)

No slides; nothing read off a slide; no URLs.
- **Laws and doctrines:** US fair use doctrine; facts/ideas not protected; substantial similarity; statutory damages; rights of publicity; human authorship requirement; US Copyright Office registration guidance on AI-generated material.
- **Cases:** plagiarism-detection case (~10+ years earlier, unnamed); Google Books; "hiding trust" (see gaps); "Thaler versus promoter" (DC District Court; see gaps); unnamed Supreme Court case on photographs and copyright.
- **Policy:** EU AI Act; Senator Schumer's "safe Innovation" initiative; bipartisan bill by Senators Blumenthal and Hawley ("US AI Act" in transcript); FTC and US Copyright Office comment processes.
- **Organisations:** Creative Commons; Engelberg Center (NYU Law); Authors Alliance; All Tech Is Human; EleutherAI (via corpus); Writers Guild of America; Federal Trade Commission; US Copyright Office; Stanford (body-cam project); DEF CON.
- **People:** Matt Sag (Emory law professor, "Snoopy problem"); Senators Schumer, Blumenthal, Hawley.
- **Other:** "Everything is a Remix" (phrase cited by Salvaggio).

## Audience Q&A

None in the material; the panel ended without audience questions.

## Notable quotes (short, verbatim, ≤ 15 words each, max 3)

- "If my mom puts up 40 ... oil paintings of the beach ... she has built a dataset" (Eryk Salvaggio; ellipses mark garbled words omitted)
- "Copyright is a pretty blunt instrument, and is extremely broad." (Dave Hansen)
- "AI is not like a guy in a box, right?" (Eryk Salvaggio)

## Material gaps and uncertainties

- **Name corrections (from corpus.json):** "Dave Hanson" → Dave Hansen; "Eric selvaggio"/"Eric" → Eryk Salvaggio; "a via", "Vienna" → Aviya Skowron; "Rebecca" → Rebekah Tweed (she introduces herself as "Rebecca Tweed" in the transcript); "Alltech is human"/"all tickets human" → All Tech Is Human. Organisations for Belcher (Filecoin Foundation), Skowron (EleutherAI) and Salvaggio (Siegel Family Endowment) come from corpus.json and are not stated in the transcript; in the panel Salvaggio was introduced as "an artist and a researcher", Hansen as executive director of the Authors Alliance, and Skowron as an ethics and policy researcher at an AI nonprofit.
- **Uncorrected likely mishearings (not confirmed by corpus or slides, left as transcribed):** "hiding trust" is probably the HathiTrust case; "Thaler versus promoter" is probably Thaler v. Perlmutter; "safe Innovation Act" and "US AI Act" may not be the exact names of the Schumer and Blumenthal–Hawley initiatives; "CO pilots" is probably GitHub Copilot; "best lawyer" in the film analogy is probably "best boy"; "growth places" probably "guardrails"; "translate like Mickey Mouse to some other problem" probably "prompt"; "fork, for example" and "robots dot dot txt" are garbles; "Matthew" in Skowron's output remarks probably refers to Matt Sag. [Interpretation]
- **Garbled passages:** Skowron's first turn (00:10:03) is badly garbled ("100 texts a month painting mom's paintings, not different category, mom's poetry"; "internal documentation by district plate"); the sense reconstructed above is the clearest reading. Her WGA remark (00:28:51) says "labor shortage", which contradicts its context (a labour/livelihood issue), and ends with an unintelligible sentence ("An executive decides that it's now your job is to material what? What the SEC is doing..."). Her memorization figures are clear in the transcript but she named no studies.
- **Speaker labels:** at 00:37:10 two speakers share one line via inline labels (Belcher asks for more output thoughts; Salvaggio defers to the copyrightability segment). Otherwise labels match content.
- No slides; no audience Q&A; the corpus abstract is empty.
