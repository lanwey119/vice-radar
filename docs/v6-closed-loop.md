# V6 feedback to production — private runtime
Run in the existing authorized local/Codex workspace, not a public GitHub artifact:
```sh
python scripts/growth_feedback.py --self-test
python scripts/growth_plan.py --self-test
python scripts/growth_plan.py --snapshots /private/snapshots.json --candidates /private/candidates.json --output /private/render-queue.json
EDITORIAL_QUEUE_PATH=/private/render-queue.json REQUIRE_GROWTH_DECISION=true python scripts/render_original_v5.py
```
Candidates supply unique episode id, brand, format, experiment, learning_platform, and variants with label, source and spoken/visual scenes. Different actual scenes are mandatory. The planner applies evidence through the chosen creative variant, keeps control for retests, and records the decision in the render manifest. No private metrics in public repos or logs. With insufficient data, assignments are exploratory, not learned. V5 renders only VICE RADAR Shorts and emits REVIEW, not publish-ready. AUTO MIND and long-form require their own compatible renderer; do not misroute. Agent profile validation is not agent execution. Real snapshots, render output, independent QA and delivery must be separately verified. No paid actions.
