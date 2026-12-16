# Follow-up Desk — design contract

Purpose: an evaluation memo that shows how changing the scored population changes error, while predictions stay fixed. Paper/result first; method details disclosed.

Visual direction: editorial field notebook, pale lavender paper #f4f1f6, plum ink #33263c, deep plum accent #643d70, ochre exclusion #956200, white-tinted #fcfaff surfaces. Georgia display, locally available Trebuchet MS body; no external assets or development credits. Custom SVG cohort strips, comparison bars and mean survival/error curves.

Spacing4/8/16/24/32/48/64. Body17 scaled px, labels14, headings28, display64 maximum; phone38. Text75ch maximum. Asymmetric opening, ruled sections, no repeated rounded-card grid.

CTA: Inspect a fold. Loading: Loading saved evidence. Error: Saved evidence could not be verified. Retry loading. Empty: No observations were excluded in this fold. Explain exact tie. Controls: four cohort buttons, five fold buttons, two selection criteria, comparison view, finite2s inclusion animation with pause/reset and static next, note/save/restore/undo/clear/export. Selection updates charts and table together. Full inherited editor/toolbar, computed workspace protected from edit.

Data: hash-verified aggregated projection only, no raw participant identifiers/outcomes. Per-fold group means/counts, selected parameters, validation48-way scores, source-shaped descriptive metrics and ordinary controls. No new browser inference. Display whole-study heterogeneity and limits before controls. No significance/gain/clinical claim.

Accessibility: focus-visible3px plum, touch44px, semantic native controls, SVG titles/accessible summary and equivalent table, loading/error live region, skip link focuses desk, responsive columns stack below800px; charts minimum labels14px, no sideways document overflow, light/dark pairs measured. Motion user-triggered only, max2s, stops on selection/hidden/reducedmotion; finite static stepping available. Print all content, toolbar hidden. Notes local only, export combines source hash/view/note.

QA: native desktop/phone/tablet, each control, actual export, persistence/failure/retry, editorCancel/rebind, keyboardskip, source links, no math drift; incomplete manual speech/OSmotion/performance explicitly reported.
