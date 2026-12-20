Draw diagrams as plain-text box drawings inside a `text` code block so they render identically in any terminal or chat view (no Mermaid, HTML, or images).

- Flow top to bottom in 3–7 boxes, at most 72 columns wide excluding right-hand notes.
- Use `┌ ─ ┐ │ └ ┘ ├ ┤ ┬ ┴ ┼` and `▼ ▶ ◀`. Split branches with `├───┐` and join side inputs with `──▶` or `◀──┘`. When two boxes share a row, put one note after the rightmost box naming both (`left ○ …; right ★ …`).
- Label arrows with what flows along them (and sizes when known, such as `image 224x224` or `top-20 passages`).
- Keep text inside boxes to short ASCII labels so wide CJK characters cannot break box alignment; put explanations in the user's language on the right as `← ★ …` (newly added, modified, or risk point) or `← ○ …` (unchanged reused, upstream, or pretrained part).
- Before sending, verify that every row of a box has equal width and that the `┬` leaving a box, its vertical `│`, and the `▼` entering the next box stay in the same column.
