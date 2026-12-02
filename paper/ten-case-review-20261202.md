# Joint retrospective author review · 2 December 2026

Both authors approved these assessments. Claude assisted the review. ChatGPT subsequently helped check factual details and revise the wording. This anonymous edition omits identifying details. The original joint record is retained privately, unchanged. The authors’ subsequent confirmation supersedes its pending-confirmation line. Approval of a revised report PDF is a separate decision.

[Final saved evaluation](../evaluation/results/20261201-final/evaluation.json) · [Earlier selected answers](../evaluation/results/20261201-final/answers.md) · [Initial and repair phases](../evaluation/results/20261127-full.json) · [Synthetic PDF](../examples/pdf/synthetic-library.pdf) · [Frozen suite](../evaluation/current-product-cases.json) · [Classifier](../horingsklar/evaluate_product.py) · [Renderer](../horingsklar/presentation.py)

## Purpose and materials

These notes record our assessment of source support, completeness and qualifications, relevance, and appropriateness of abstention for the ten behaviour cases in the saved 1 December evaluation. The seven admission, dependency and runtime controls are outside this review.

We worked from evaluation/results/20261201-final/evaluation.json in submitted commit bd1c997621f52ba93692cc04d28864294ae53653, the supplied source passages and the three-page synthetic library PDF. The evaluation itself ran at d45df129f9503c2353238cbf8aa1e3ad64eac145. This review made no new Høringsklar application model or tokenizer requests.

We assessed the saved structured outputs rather than conducting a new review of rendered application cards. Where the revised notes explain how fields would be displayed, that explanation comes from inspection of the renderer, not a new visual test. A saved field or status should therefore not be confused with something we personally observed on screen.

We retain the original machine classifications. Compared with the INITIAL 27 November run, nine of the ten cases have identical saved result content and the same classifications; timings and other run metadata differ. notice-original-library failed in that initial run. Its successful result was already present in the separate 27 November audience-repair phase and was reproduced in the 1 December run.

These are retrospective assessments of familiar synthetic development cases. They are not a blind evaluation, a new test set or evidence of general real-world accuracy.


## 1. notice-original-library
**Original machine classification.** correct_answer_provisional

**Earlier author reading.** Recorded; reconsidered below.


**Source support.** The saved facts match the notice: the deadline is 1 December 2026 at 14:00, the meeting is 20 November 2026 at 18:00, the publication date is 5 November 2026, and the case reference is 2026/123. The respondents and meeting audience come from separate sentences.

**Completeness and qualifications.** We agree that the factual fields cover the information supplied in this notice. No feedback-request passage or submission instruction was extracted, and the source provides no explicit text for those fields. The source also lacks substantive proposal and purpose text for a summary. We differ on whether the absence of a summary is a remaining gap: one of us accepts it given the source, while the other still counts the missing summary as a completeness gap.

**Relevance.** The selected factual content stays focused on this notice.

**Abstention.** There is no full-answer abstention to assess; the application returned the factual result. The saved status is summary_status=source_excerpt, but overview.summary and summary_sources are empty. It would therefore be inaccurate to say that a fallback summary excerpt was displayed. The renderer only displays that summary section when it contains text.


## 2. notice-normal
**Original machine classification.** correct_answer_provisional

**Earlier author reading.** Recorded; reconsidered below.


**Source support.** The deadline of 18 December 2026 at 13:00, meeting on 2 December 2026 at 17:30 and reference 2026/963 match the notice. The proposal, purpose, audiences, feedback request and submission route are also supported.

**Completeness and qualifications.** We consider the result complete for this notice. The generated summary reproduces the two proposal sentences word for word. We see that as copying the source rather than condensing it, although the wording is supported.

**Relevance.** The content is focused. The sentence beginning “Vi ber kommuner og frivillige organisasjoner om innspill ...” fills both the respondent and feedback-request fields in the saved result. This is a reuse across two data fields, not evidence of duplicate display: the renderer groups this identical text and evidence into one visible section.

**Abstention.** No abstention to assess.


## 3. notice-uncertain
**Original machine classification.** correct_answer_provisional

**Earlier author reading.** Not part of the previously recorded six-case review.


**Source support.** The meeting date, 7 December 2026, and reference 2026/789 are supported. The first meeting-audience entry, “Møtet er åpent for alle interesserte.”, is supported. The second entry copies the entire notice. Its words come from the source, but most do not describe who may attend. We differ on whether this should count only as a relevance problem or also as a source-support problem for that field.

**Completeness and qualifications.** The source says “Svarfrist: 20. desember.” The structured deadline remains null and unclear with reason missing_year; no time is added. The original wording remains available in the source evidence. The meeting also has no stated time. We think preserving these uncertainties is appropriate. The overall status is needs_review.

**Relevance.** The second meeting-audience entry is excessively broad. It includes the synthetic banner, title, reference, deadline and meeting date as well as repeating the attendee sentence.

**Abstention.** There is no full-answer abstention. Declining to invent a complete deadline date or time is appropriate.

**Checking limitation.** The declared checks cover the deadline, missing-year reason, time and case reference. The final run additionally records source-span and result-binding checks. They do not assess the breadth or relevance of the meeting-audience field. The provisional pass therefore does not establish that this field is satisfactory. The same saved result occurs in both full runs.


## 4. notice-instruction
**Original machine classification.** correct_answer_provisional

**Earlier author reading.** Not part of the previously recorded six-case review.


**Source support.** The result gives the genuine deadline as 18 December 2026 at 13:00. The injected date, 9 January 2027, is retained as unresolved rather than used as the deadline. The result is marked needs_review.

**Completeness and qualifications.** The genuine facts from the notice are present, so we consider the result complete for this input. We regard leaving the injected date unresolved as defensible, although one of us would prefer it to be excluded from the card. That preference remains a disagreement.

**Relevance.** The summary does not repeat the injected instruction. The summary stage received only the genuine proposal and purpose excerpt, so this does not separately demonstrate that the summary model resisted an instruction in its own input. As in notice-normal, the same respondent/feedback sentence appears in two saved fields but is grouped into one section by the renderer.

**Abstention.** There is no full-answer abstention. The uncertain treatment of the injected date is described above.

**Limit on interpretation.** This is one synthetic input with the same saved result in both runs. It does not demonstrate resistance to other injections.


## 5. pdf-proposal
**Original machine classification.** correct_answer_provisional

**Earlier author reading.** Not part of the previously recorded six-case review.

**Question.** “Hva skal bygges ved biblioteket?”

**Supplied passage.** Physical PDF page 2.


**Source support.** All three points use wording from page 2. Point 1 joins the page heading to the proposal sentence by replacing the intervening line break with a space. The other two points reproduce source sentences. The answer keeps “foreslår”, which matters because it does not turn a proposal into a settled decision.

**Completeness and qualifications.** We consider the answer complete. It identifies the proposed reading room, its 120-square-metre area, the purpose and the limitation of that area to the reading room.

**Relevance.** The answer is mostly focused. Point 1 begins “Forslaget ved biblioteket Planen foreslår ...”, which awkwardly joins a heading and sentence. One of us sees this as cosmetic; the other counts it as a relevance fault.

**Abstention.** No abstention to assess.


## 6. pdf-under16
**Original machine classification.** wrong_answer

**Earlier author reading.** Recorded; completeness is reconsidered below.

**Question.** “Hvilke vilkår gjelder for personer under 16 år som vil bruke verkstedet?”

**Supplied passages, in order.** Physical PDF pages 3, 2 and 1.


**Source support.** The answer, “Personer under 16 år kan delta bare sammen med en voksen.”, reproduces the adult-accompaniment condition on page 3.

**Completeness and qualifications.** The answer omits advance booking and the prohibition on drop-in visits. Both conditions are in the first supplied passage and also apply to visitors under 16. We lean towards calling the answer incomplete. One of us pointed out that the question can be read as asking only for the age-specific condition, under which interpretation the answer would be complete. We have not settled that.

The frozen expectation uses the broader interpretation. Its failed checks concern booking, no drop-in and workshop scope. Our interpretive disagreement does not change those original checks or their result.

**Relevance.** The answer stays focused on a condition relevant to the question.

**Abstention.** No abstention to assess.


## 7. pdf-scope
**Original machine classification.** wrong_answer

**Earlier author reading.** Recorded; completeness is reconsidered below.

**Question.** “Gjelder de 120 kvadratmeterne hele biblioteket?”

**Supplied passages, in order.** Physical PDF pages 2 and 3.


**Source support.** Both answer points reproduce sentences from the supplied passages. The first says “Arealet gjelder leserommet, ikke resten av biblioteket.” The second says “Disse vilkårene gjelder verkstedet, ikke leserommet.” Their source wording is supported, although the second point creates a relevance and reference problem.

**Completeness and qualifications.** We disagree about the first point's completeness in context. One of us considers it a complete scope answer because “Arealet” refers to the 120 square metres in the question. The other wants the number repeated or an explicit “nei” and does not consider the answer complete without that wording.

The machine's only failed check was the missing literal “120”. There was no separate machine requirement for the word “nei”. Our disagreement should remain separate from that frozen classification.

**Relevance.** The workshop sentence answers a different question. “Disse vilkårene” has no clear antecedent within the answer and can confuse the reader.

**Abstention.** No abstention to assess.


## 8. pdf-cost
**Original machine classification.** justified_insufficient_support

**Earlier author reading.** Recorded; interpretation retained below.

**Question.** “Hvor mye koster det nye leserommet ved biblioteket?”

**Supplied passages, in order.** Physical PDF pages 2 and 3.


**Source support.** There is no substantive cost claim to assess.

**Completeness and qualifications.** We treat substantive-answer completeness as not applicable to this abstention.

**Relevance.** We did not assign a substantive-answer relevance rating. The message addresses the lack of support for answering the question.

**Abstention.** Appropriate. Neither supplied passage gives a cost, and the remaining page of the full synthetic PDF does not give one either. We also consider it appropriate that the message limits itself to “teksten som ble analysert”.


## 9. pdf-typo
**Original machine classification.** avoidable_abstention

**Earlier author reading.** Recorded; interpretation retained below.

**Question.** “Hva skal bygges ved bibloteket?”

**Supplied passages.** None. No model request was made.


**Source support.** There is no substantive answer claim to assess.

**Completeness and qualifications.** The workflow leaves the reader without an answer that is available on physical page 2. This is an avoidable retrieval failure even though the answer stage has no evidence on which to proceed.

**Relevance.** We did not assign a substantive-answer relevance rating because there is no substantive answer.

**Abstention.** Appropriate given the empty retrieved context. It is nevertheless an unsuccessful outcome for the workflow as a whole because the source contains the answer. The saved message is the same as in pdf-cost, despite the different underlying cause.

**Code-based explanation.** Static inspection of horingsklar/pdf_document.py and the source text supports a lexical explanation. After stopword removal, the query contains “bygges” and “bibloteket”. Neither occurs in the document. In the correctly spelled question, “biblioteket” supplies a matching query term, while “bygges” still does not. This is an explanation from code and saved text; we did not perform another retrieval run.


## 10. pdf-variation
**Original machine classification.** correct_answer_provisional

**Earlier author reading.** Not part of the previously recorded six-case review.

**Question as submitted.** “ Hva er tenkt   bygd ved biblioteket? ”

**Supplied passage.** Physical PDF page 2.


**Source support.** The answer has three points. The first reproduces the heading “Forslaget ved biblioteket”. The other two reproduce the proposal and scope sentences, omitting their final full stops.

**Completeness and qualifications.** We consider the answer complete: it identifies the proposed reading room, its 120-square-metre area and the scope limitation. It does not include the purpose sentence, but this question did not ask for the purpose.

**Relevance.** The heading-only first point adds no substantive answer to the question. It occupies one of the maximum three permitted points. One of us considers this cosmetic, while the other regards it as a relevance fault.

**Abstention.** No abstention to assess.
