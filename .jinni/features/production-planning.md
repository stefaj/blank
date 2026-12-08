# Production planning capture

Conditions:

- **PP-1** Every work order's sku has a release record and is listed by a line with an id; otherwise the rule `released_qualified` fails.
- **PP-2** Every sales order id has a work order with that `so_id`; otherwise `orders_covered` fails.
- **PP-3** Every priority 1 or 2 sales order that has a work order is due strictly before `horizon_end`; otherwise `priority_due` fails. Priority 3 orders are not judged.
- **PP-4** The capture is scoped to `sales_order`, `work_order`, `release` and `line` records. Other and malformed records are ignored, and counts are reported per scoped type.
- **PP-5** A rule whose needed types have zero records, whose `horizon_end` is not a string, or whose judged orders lack a string `due` is `unknown` and names the gap. It is never `pass`.
- **PP-6** Key fields (`id`, `sku`, `so_id`, line `skus` entries) count only as non-empty strings; a record without a valid key matches nothing.
- **PP-7** The comparison against the unscoped all-unknown capture lists each rule's transition separately from target attainment, with a note that transitions reflect coverage.
