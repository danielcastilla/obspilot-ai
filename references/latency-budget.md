# Latency budget
Use explicit gateway service and threshold. For each trace calculate root duration minus candidate interval, and maximum candidate duration = threshold minus remaining time. Negative budget means optimizing candidate alone cannot suffice. Counterfactual assumes all savings transfer to root, no other changes; overlapping/asynchronous work can invalidate it. Report required reduction and never present estimates as measured outcomes.

Group budgets by explicit root status and observed milestone sequence. Do not mix failed and successful routes. Multi-component savings may be added only for verified disjoint sequential intervals with full transfer; otherwise provide bounds or decline estimation.
