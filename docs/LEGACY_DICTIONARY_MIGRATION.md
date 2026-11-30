# Legacy dictionary migration — 30 Nov 2026

Explicit authorized copy into an empty protected dictionary slot, checked legacy source hash and profile generation, existing queue objects retained, no overwrite or source deletion. Three new Windows tests verify copy, stale receipts, cancellation and malformed source. CI pending.

Legacy meeting checkpoints and batch signatures use different processing plans from protected jobs. They must not be represented as authenticated protected transcription receipts. Preserve original legacy data unchanged; migration of historical meetings/queues is not completed by this adapter. No automatic rerun or conversion, user activation, package or changes to installed 1.0.2. release_allowed=false.
